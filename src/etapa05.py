# [IA] Gemini - 02/12/2026 - Script da Etapa 5: permanência média teórica vs empírica (corridas
# não censuradas), histograma do nível 4 vs distribuição geométrica, matriz de primeira passagem M
# por dois métodos (sistemas 3x3 e matriz fundamental Z), fórmula de Kac e tempos empíricos 1->4 e 4->1.
"""Etapa 5: quanto tempo se fica e quanto se demora a chegar?"""
import pathlib

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from etapa03 import estimar_P, ler_contagens
from markov import (
    matriz_primeira_passagem_fundamental,
    matriz_primeira_passagem_sistemas,
    permanencia_media_teorica,
    pi_sistema_linear,
    verificar_estocastica,
)


def carregar_serie_ordenada(caminho_csv: pathlib.Path) -> pd.DataFrame:
    """Lê o CSV de um município, ordena por SE e remove duplicatas."""
    df = pd.read_csv(caminho_csv)
    df = (
        df.sort_values("SE", ascending=True)
        .drop_duplicates(subset=["SE"], keep="first")
        .reset_index(drop=True)
    )
    df["data_dt"] = pd.to_datetime(df["data_iniSE"], errors="coerce")
    return df


def extrair_corridas_nao_censuradas(df: pd.DataFrame) -> dict[int, list[int]]:
    """Extrai durações (em semanas) de corridas completas no mesmo nível.

    Exclui corridas censuradas:
      - pelo início da série (primeira observação);
      - pelo fim da série (última observação);
      - por lacunas de datas (intervalo != 7 dias) ou nível ausente (NaN).
    """
    corridas: dict[int, list[int]] = {1: [], 2: [], 3: [], 4: []}
    n = len(df)
    if n < 3:
        return corridas

    # Quebra a série em blocos contíguos (sem lacunas de data nem NaN de nível)
    blocos: list[list[int]] = []
    bloco_atual: list[int] = []

    for i in range(n):
        data_i = df.loc[i, "data_dt"]
        nivel_i = df.loc[i, "nivel"]

        if pd.isna(data_i) or pd.isna(nivel_i):
            if bloco_atual:
                blocos.append(bloco_atual)
                bloco_atual = []
            continue

        if not bloco_atual:
            bloco_atual = [int(nivel_i)]
        else:
            data_ant = df.loc[i - 1, "data_dt"]
            if pd.notna(data_ant) and (data_i - data_ant).days == 7:
                bloco_atual.append(int(nivel_i))
            else:
                blocos.append(bloco_atual)
                bloco_atual = [int(nivel_i)]

    if bloco_atual:
        blocos.append(bloco_atual)

    # Dentro de cada bloco contíguo, agrupa sequências do mesmo nível.
    # A primeira e a última sequência de CADA bloco são censuradas (pelo início/fim
    # da série ou pela lacuna que delimitou o bloco).
    for bloco in blocos:
        runs: list[tuple[int, int]] = []
        nivel_atual = bloco[0]
        duracao = 1

        for nv in bloco[1:]:
            if nv == nivel_atual:
                duracao += 1
            else:
                runs.append((nivel_atual, duracao))
                nivel_atual = nv
                duracao = 1
        runs.append((nivel_atual, duracao))

        # Mantém apenas as corridas internas (que tiveram transição observada antes e depois)
        if len(runs) > 2:
            for nv, dur in runs[1:-1]:
                corridas[nv].append(dur)

    return corridas


def extrair_tempos_primeira_passagem(
    df: pd.DataFrame, origem: int, destino: int
) -> list[int]:
    """Mede tempos empíricos (em semanas) de primeira passagem de `origem` até `destino`.

    Para cada semana em que o município está no nível `origem`, avança semana a semana
    (exigindo intervalos exatos de 7 dias) até atingir `destino` pela primeira vez.
    Se houver lacuna ou fim de série antes de alcançar `destino`, a trajetória é censurada
    e descartada.
    """
    tempos: list[int] = []
    n = len(df)

    for i in range(n - 1):
        if pd.isna(df.loc[i, "nivel"]) or int(df.loc[i, "nivel"]) != origem:
            continue
        if pd.isna(df.loc[i, "data_dt"]):
            continue

        passos = 0
        for j in range(i + 1, n):
            d_ant = df.loc[j - 1, "data_dt"]
            d_atual = df.loc[j, "data_dt"]
            nv_atual = df.loc[j, "nivel"]

            if pd.isna(d_ant) or pd.isna(d_atual) or pd.isna(nv_atual):
                break
            if (d_atual - d_ant).days != 7:
                break

            passos += 1
            if int(nv_atual) == destino:
                tempos.append(passos)
                break

    return tempos


def plotar_histograma_nivel4(
    duracoes: list[int],
    p44: float,
    titulo: str,
    caminho_saida: pathlib.Path,
) -> None:
    """Compara o histograma empírico das durações no nível 4 com a geométrica teórica."""
    fig, ax = plt.subplots(figsize=(7, 4.5))

    if len(duracoes) > 0:
        max_k = max(max(duracoes), 10)
        bins = np.arange(0.5, max_k + 1.5, 1.0)
        ax.hist(
            duracoes,
            bins=bins,
            density=True,
            color="#bdbdbd",
            edgecolor="black",
            alpha=0.85,
            label=f"Observado (n = {len(duracoes)} corridas)",
        )
    else:
        max_k = 10

    k_vals = np.arange(1, max_k + 1)
    pmf_geom = (p44 ** (k_vals - 1)) * (1.0 - p44)
    ax.plot(
        k_vals,
        pmf_geom,
        color="black",
        linestyle="--",
        marker="o",
        markersize=5,
        linewidth=1.5,
        label=f"Geométrica teórica (p₄₄ = {p44:.4f})",
    )

    ax.set_xlabel("Duração da corrida no nível 4 (semanas)")
    ax.set_ylabel("Densidade / Probabilidade")
    ax.set_title(titulo)
    ax.set_xticks(k_vals if max_k <= 20 else np.arange(1, max_k + 1, 2))
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(fontsize=8.5)
    fig.tight_layout()
    fig.savefig(caminho_saida, dpi=300)
    plt.close(fig)


def executar_etapa5() -> None:
    raiz = pathlib.Path(__file__).resolve().parent.parent
    dir_raw = raiz / "data" / "raw"
    dir_tabelas = raiz / "results" / "tabelas"
    dir_figuras = raiz / "results" / "figuras"

    dir_tabelas.mkdir(parents=True, exist_ok=True)
    dir_figuras.mkdir(parents=True, exist_ok=True)

    df_aud = pd.read_csv(dir_tabelas / "e1_auditoria.csv")
    todos_geocodes = sorted(df_aud["geocode"].tolist())

    cenarios = [
        ("serra", "Serra (3205002)", [3205002]),
        ("linhares", "Linhares (3203205)", [3203205]),
        ("es", "Espírito Santo (Agregado)", todos_geocodes),
    ]

    linhas_permanencia = []
    linhas_passagem = []

    for slug, nome, geocodes in cenarios:
        P = estimar_P(ler_contagens(dir_tabelas / f"e2_C_{slug}.csv"))
        verificar_estocastica(P, tol=1e-12)
        pi = pi_sistema_linear(P)

        # 1. Matriz de primeira passagem M por dois caminhos independentes
        M_sis = matriz_primeira_passagem_sistemas(P)
        M_fun = matriz_primeira_passagem_fundamental(P, pi)

        # Verificações obrigatórias: concordância entre métodos e Fórmula de Kac (< 1e-10)
        dif_M = float(np.max(np.abs(M_sis - M_fun)))
        erro_kac = float(np.max(np.abs(np.diag(M_sis) - (1.0 / pi))))
        assert dif_M < 1e-10, f"Métodos de M divergem em {nome}: {dif_M:.2e}"
        assert erro_kac < 1e-10, f"Fórmula de Kac violada em {nome}: {erro_kac:.2e}"

        # Salva a matriz M (6 casas decimais)
        rotulos = ["nivel_1", "nivel_2", "nivel_3", "nivel_4"]
        pd.DataFrame(M_sis, index=rotulos, columns=rotulos).round(6).to_csv(
            dir_tabelas / f"e5_M_{slug}.csv"
        )

        # 2. Permanência média teórica vs empírica (corridas não censuradas)
        perm_teorica = permanencia_media_teorica(P)
        corridas_totais: dict[int, list[int]] = {1: [], 2: [], 3: [], 4: []}
        tempos_14_emp: list[int] = []
        tempos_41_emp: list[int] = []

        for g in geocodes:
            df_mun = carregar_serie_ordenada(dir_raw / f"{g}.csv")
            corr_mun = extrair_corridas_nao_censuradas(df_mun)
            for nv in [1, 2, 3, 4]:
                corridas_totais[nv].extend(corr_mun[nv])

            tempos_14_emp.extend(extrair_tempos_primeira_passagem(df_mun, origem=1, destino=4))
            tempos_41_emp.extend(extrair_tempos_primeira_passagem(df_mun, origem=4, destino=1))

        for nv in [1, 2, 3, 4]:
            obs = corridas_totais[nv]
            media_obs = float(np.mean(obs)) if obs else np.nan
            dp_obs = float(np.std(obs, ddof=1)) if len(obs) > 1 else np.nan
            linhas_permanencia.append({
                "cenario": nome,
                "nivel": nv,
                "p_ii": round(float(P[nv - 1, nv - 1]), 6),
                "permanencia_teorica": round(float(perm_teorica[nv - 1]), 6),
                "n_corridas_obs": len(obs),
                "permanencia_obs_media": round(media_obs, 6) if pd.notna(media_obs) else None,
                "permanencia_obs_dp": round(dp_obs, 6) if pd.notna(dp_obs) else None,
            })

        # Gráfico do nível 4: histograma observado vs geométrica teórica
        plotar_histograma_nivel4(
            corridas_totais[4],
            float(P[3, 3]),
            f"Duração no Nível 4 (Vermelho) — {nome}",
            dir_figuras / f"e5_geom_nivel4_{slug}.png",
        )

        # 3. Resumo de primeira passagem (m_14, m_41, Kac e tempos empíricos)
        linhas_passagem.append({
            "cenario": nome,
            "m14_teorico": round(float(M_sis[0, 3]), 6),
            "m14_emp_media": round(float(np.mean(tempos_14_emp)), 6) if tempos_14_emp else None,
            "m14_emp_mediana": round(float(np.median(tempos_14_emp)), 6) if tempos_14_emp else None,
            "m14_n_trajetorias": len(tempos_14_emp),
            "m41_teorico": round(float(M_sis[3, 0]), 6),
            "m41_emp_media": round(float(np.mean(tempos_41_emp)), 6) if tempos_41_emp else None,
            "m41_emp_mediana": round(float(np.median(tempos_41_emp)), 6) if tempos_41_emp else None,
            "m41_n_trajetorias": len(tempos_41_emp),
            "erro_kac_max": erro_kac,
            "dif_M_sistemas_vs_Z": dif_M,
        })

    pd.DataFrame(linhas_permanencia).to_csv(dir_tabelas / "e5_permanencia.csv", index=False)
    pd.DataFrame(linhas_passagem).to_csv(dir_tabelas / "e5_primeira_passagem.csv", index=False)


if __name__ == "__main__":
    executar_etapa5()
# [/IA]