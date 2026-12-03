# [IA] Claude (Anthropic, Opus 5.5) - 03/12/2026 - Script da Etapa 6, partes (a) e (b), desenvolvido
# com o auxílio de inteligência artificial, para dar mais agilidade à produção do trabalho: tempo
# até o primeiro vermelho (nível 4 absorvente) e probabilidade de chegar ao vermelho antes de
# voltar ao verde (B = N R, com transientes {2, 3} e absorventes {1, 4}).
"""Etapa 6: quando o amarelo acende, o vermelho virá? (cadeia absorvente)"""
import pathlib

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from etapa03 import estimar_P, ler_contagens
from etapa05 import carregar_serie_ordenada
from markov import (
    decompor_absorvente,
    erros_serie_neumann,
    intervalo_wilson,
    menor_m_norma_inf_menor_que_1,
    matriz_fundamental_absorvente,
    matriz_primeira_passagem_sistemas,
    prob_absorcao,
    prob_absorcao_sistema,
    tempo_absorcao,
    tempo_absorcao_sistema,
    variancia_absorcao,
    verificar_estocastica,
)

# Índices começam em 0: nível 1 = 0, ..., nível 4 = 3.
TRANSIENTES_A, ABSORVENTES_A = [0, 1, 2], [3]   # parte (a): só o vermelho é absorvente
TRANSIENTES_B, ABSORVENTES_B = [1, 2], [0, 3]   # parte (b): verde e vermelho são absorventes

CENARIOS = [
    ("serra", "Serra (3205002)"),
    ("linhares", "Linhares (3203205)"),
    ("es", "Espírito Santo (Agregado)"),
]


def parte_a(P: np.ndarray, nome: str) -> tuple[list[dict], np.ndarray]:
    """(a) Nível 4 absorvente: N, t, variância e desvio-padrão até o primeiro vermelho."""
    Q, _ = decompor_absorvente(P, TRANSIENTES_A, ABSORVENTES_A)
    N = matriz_fundamental_absorvente(Q)
    t = tempo_absorcao(N)
    var = variancia_absorcao(N, t)

    # Verificação independente: t pela inversa (N·1) e pelo sistema (I - Q) t = 1
    t_sis = tempo_absorcao_sistema(Q)
    dif_t = float(np.max(np.abs(t - t_sis)))
    assert dif_t < 1e-10, f"t diverge entre inversa e sistema em {nome}: {dif_t:.2e}"

    # Conferência cruzada com a Etapa 5: t a partir do nível i é o m_i4 de primeira passagem
    m_4 = matriz_primeira_passagem_sistemas(P)[:3, 3]
    dif_m = float(np.max(np.abs(t - m_4)))
    assert dif_m < 1e-8, f"t difere de m_i4 (Etapa 5) em {nome}: {dif_m:.2e}"

    linhas = []
    for pos, i in enumerate(TRANSIENTES_A):
        linhas.append({
            "cenario": nome,
            "nivel_inicial": i + 1,
            "t_semanas": round(float(t[pos]), 6),
            "variancia": round(float(var[pos]), 6),
            "desvio_padrao": round(float(np.sqrt(var[pos])), 6),
            "dif_t_inversa_vs_sistema": dif_t,
            "dif_t_vs_m_i4_etapa5": dif_m,
        })
    return linhas, N


def parte_b(P: np.ndarray, nome: str) -> list[dict]:
    """(b) Transientes {2, 3}, absorventes {1, 4}: B = N R."""
    Q, R = decompor_absorvente(P, TRANSIENTES_B, ABSORVENTES_B)
    N = matriz_fundamental_absorvente(Q)
    B = prob_absorcao(N, R)

    # Verificação obrigatória: B·1 = 1 (a cadeia sempre termina no verde ou no vermelho)
    somas = B.sum(axis=1)
    assert np.allclose(somas, 1.0, atol=1e-12), f"B·1 != 1 em {nome}: {somas}"

    # Verificação independente: B pela inversa e pelo sistema (I - Q) B = R
    dif_B = float(np.max(np.abs(B - prob_absorcao_sistema(Q, R))))
    assert dif_B < 1e-10, f"B diverge entre inversa e sistema em {nome}: {dif_B:.2e}"

    linhas = []
    for pos, i in enumerate(TRANSIENTES_B):
        linhas.append({
            "cenario": nome,
            "nivel_inicial": i + 1,
            "prob_verde_antes": round(float(B[pos, 0]), 6),
            "prob_vermelho_antes": round(float(B[pos, 1]), 6),
            "soma_linha": float(somas[pos]),
            "dif_B_inversa_vs_sistema": dif_B,
        })
    return linhas


# [IA] Claude (Anthropic, Opus 5.5) - 03/12/2026 - Partes (c) e (d) da Etapa 6 desenvolvidas com o
# auxílio de inteligência artificial, para dar mais agilidade à produção do trabalho: verificação
# empírica de B por episódios 1 -> 2 e convergência da série de Neumann.
K_NEUMANN = [0, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000]
ESTILOS = [("-", "o"), ("--", "s"), (":", "^")]


def extrair_episodios(df: pd.DataFrame) -> dict[str, int]:
    """(c) Episódios que começam na entrada no nível 2 vindo do nível 1 e terminam na
    primeira visita ao nível 1 ou ao nível 4.

    Regras:
      - a entrada 1 -> 2 precisa ser em semanas consecutivas (intervalo de 7 dias);
      - o episódio é seguido semana a semana; se aparecer lacuna, nível ausente ou o fim
        da série antes de chegar a 1 ou 4, ele é censurado e não entra na proporção.
    Retorna a contagem de episódios terminados no 4, no 1 e censurados.
    """
    niveis = df["nivel"].to_numpy()
    datas = df["data_dt"].to_numpy()
    n = len(df)

    def consecutivas(a: int, b: int) -> bool:
        return (not pd.isna(niveis[a]) and not pd.isna(niveis[b])
                and not pd.isna(datas[a]) and not pd.isna(datas[b])
                and (datas[b] - datas[a]) == np.timedelta64(7, "D"))

    resultado = {"terminou_4": 0, "terminou_1": 0, "censurado": 0}
    for t in range(1, n):
        if not consecutivas(t - 1, t) or niveis[t - 1] != 1 or niveis[t] != 2:
            continue                      # não é uma entrada 1 -> 2
        fim = None
        for s in range(t + 1, n):
            if not consecutivas(s - 1, s):
                break                     # lacuna: episódio censurado
            if niveis[s] in (1, 4):
                fim = int(niveis[s])
                break
        if fim == 4:
            resultado["terminou_4"] += 1
        elif fim == 1:
            resultado["terminou_1"] += 1
        else:
            resultado["censurado"] += 1
    return resultado


def parte_c(P: np.ndarray, nome: str, csvs: list[pathlib.Path]) -> dict:
    """(c) Compara a proporção observada de episódios terminados no 4 com B[2 -> 4]."""
    Q, R = decompor_absorvente(P, TRANSIENTES_B, ABSORVENTES_B)
    B_2_4 = float(prob_absorcao(matriz_fundamental_absorvente(Q), R)[0, 1])

    total = {"terminou_4": 0, "terminou_1": 0, "censurado": 0}
    for caminho in csvs:
        for chave, valor in extrair_episodios(carregar_serie_ordenada(caminho)).items():
            total[chave] += valor

    n_ep = total["terminou_4"] + total["terminou_1"]
    prop = total["terminou_4"] / n_ep if n_ep else float("nan")
    ic_inf, ic_sup = intervalo_wilson(total["terminou_4"], n_ep)
    return {
        "cenario": nome,
        "B_2_para_4_modelo": round(B_2_4, 6),
        "n_episodios": n_ep,
        "n_terminou_4": total["terminou_4"],
        "n_terminou_1": total["terminou_1"],
        "n_censurados": total["censurado"],
        "proporcao_obs_4": round(prop, 6),
        "ic95_inf": round(ic_inf, 6),
        "ic95_sup": round(ic_sup, 6),
        "B_dentro_do_ic": bool(ic_inf <= B_2_4 <= ic_sup),
    }


def parte_d(P: np.ndarray, nome: str) -> tuple[list[dict], dict[int, float]]:
    """(d) Confere N = (I - Q)^-1 pela soma parcial de Neumann, com o nível 4 absorvente."""
    Q, _ = decompor_absorvente(P, TRANSIENTES_A, ABSORVENTES_A)
    erros = erros_serie_neumann(Q, K_NEUMANN)
    m = menor_m_norma_inf_menor_que_1(Q)
    raio = float(np.max(np.abs(np.linalg.eigvals(Q))))   # raio espectral de Q

    linhas = [{
        "cenario": nome,
        "K": K,
        "erro_L1_SK_vs_N": erro,
        "menor_m_norma_inf_Qm_menor_1": m,
        "raio_espectral_Q": round(raio, 6),
    } for K, erro in erros.items()]
    return linhas, erros


def plotar_neumann(erros_por_cenario: dict[str, dict[int, float]], caminho: pathlib.Path) -> None:
    """Erro ||S_K - N||_1 contra K em escala log, um tipo de linha/marcador por cenário."""
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for (nome, erros), (ls, marcador) in zip(erros_por_cenario.items(), ESTILOS):
        K = np.array(list(erros.keys()))
        e = np.maximum(np.array(list(erros.values())), 1e-16)   # evita log(0)
        ax.loglog(K[1:], e[1:], linestyle=ls, marker=marcador, color="black", label=nome)
    ax.set_xlabel("K (número de termos da soma)")
    ax.set_ylabel(r"$\|\sum_{k=0}^{K} Q^k - N\|_1$")
    ax.set_title("Convergência da série de Neumann (nível 4 absorvente)")
    ax.grid(True, which="both", linestyle=":", alpha=0.4)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(caminho, dpi=300)
    plt.close(fig)
# [/IA]


def executar_etapa6() -> None:
    raiz = pathlib.Path(__file__).resolve().parent.parent
    dir_tabelas = raiz / "results" / "tabelas"
    dir_figuras = raiz / "results" / "figuras"
    dir_raw = raiz / "data" / "raw"
    dir_figuras.mkdir(parents=True, exist_ok=True)

    csvs_por_cenario = {
        "serra": [dir_raw / "3205002.csv"],
        "linhares": [dir_raw / "3203205.csv"],
        "es": sorted(dir_raw.glob("*.csv")),
    }

    linhas_a, linhas_b, linhas_c, linhas_d = [], [], [], []
    erros_neumann = {}
    for slug, nome in CENARIOS:
        P = estimar_P(ler_contagens(dir_tabelas / f"e2_C_{slug}.csv"))
        verificar_estocastica(P, tol=1e-12)

        linhas_c.append(parte_c(P, nome, csvs_por_cenario[slug]))
        ld, erros = parte_d(P, nome)
        linhas_d.extend(ld)
        erros_neumann[nome] = erros

        la, N_a = parte_a(P, nome)
        linhas_a.extend(la)
        rotulos = ["nivel_1", "nivel_2", "nivel_3"]
        pd.DataFrame(N_a, index=rotulos, columns=rotulos).round(6).to_csv(
            dir_tabelas / f"e6_N_vermelho_{slug}.csv"
        )

        linhas_b.extend(parte_b(P, nome))

    pd.DataFrame(linhas_a).to_csv(dir_tabelas / "e6_tempo_ate_vermelho.csv", index=False)
    pd.DataFrame(linhas_b).to_csv(dir_tabelas / "e6_B_verde_vermelho.csv", index=False)
    pd.DataFrame(linhas_c).to_csv(dir_tabelas / "e6_episodios_empiricos.csv", index=False)
    pd.DataFrame(linhas_d).to_csv(dir_tabelas / "e6_neumann.csv", index=False)
    plotar_neumann(erros_neumann, dir_figuras / "e6_neumann.png")


if __name__ == "__main__":
    executar_etapa6()
# [/IA]
