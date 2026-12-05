# [IA] Claude (Anthropic, Opus 5.5) - 04/12/2026 - Script da Etapa 8, parte (a), desenvolvido com o
# auxílio de inteligência artificial, para dar mais agilidade à produção do trabalho: sazonalidade no
# ES agregado (P_A e P_B por semestre epidemiológico), teste de homogeneidade G² por duas
# implementações e matriz anual A = P_A^26 P_B^26 com sua distribuição estacionária.
"""Etapa 8: a dinâmica é a mesma em toda parte e em todo tempo?"""
import pathlib

import hashlib
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import chi2

from etapa03 import ler_contagens
from etapa05 import carregar_serie_ordenada
from etapa03 import estimar_P
from markov import (
    autovalores_ordenados,
    bic,
    contar_transicoes,
    contar_transicoes_sazonais,
    contar_triplas,
    estatistica_G2,
    estatistica_G2_scipy,
    indice_par,
    loglik_ordem1,
    loglik_ordem2,
    marginais_pares,
    matriz_primeira_passagem_sistemas,
    matriz_segunda_ordem,
    menor_k_positivo,
    pi_autovetor,
    pi_sistema_linear,
    residuo_estacionario,
    potencia_quadrados_sucessivos,
    verificar_estocastica,
)

CORTE_SE = 26          # SE 1-26 = semestre A; SE 27 em diante = semestre B
N_SEMANAS = 26         # A = P_A^26 · P_B^26
ROTULOS = ["nivel_1", "nivel_2", "nivel_3", "nivel_4"]


def normalizar(C: np.ndarray) -> np.ndarray:
    """P̂ = C / n_i (máxima verossimilhança)."""
    C = np.asarray(C, dtype=float)
    assert np.all(C.sum(axis=1) > 0), "Linha sem transições: P̂ indefinida"
    return C / C.sum(axis=1, keepdims=True)


def parte_a(dir_raw: pathlib.Path, dir_tabelas: pathlib.Path) -> None:
    """(a) Sazonalidade no ES agregado."""
    # Contagens por semestre, somando os 78 municípios (mesmo tratamento das etapas anteriores)
    C_A = np.zeros((4, 4), dtype=int)
    C_B = np.zeros((4, 4), dtype=int)
    for caminho in sorted(dir_raw.glob("*.csv")):
        df = carregar_serie_ordenada(caminho)
        a, b = contar_transicoes_sazonais(df["nivel"], df["data_dt"], df["SE"] % 100, CORTE_SE)
        C_A += a
        C_B += b

    # Verificação: os dois semestres juntos reproduzem a matriz de contagens do ES da Etapa 2
    C_es = ler_contagens(dir_tabelas / "e2_C_es.csv").astype(int)
    assert np.array_equal(C_A + C_B, C_es), "C_A + C_B difere de C do ES (Etapa 2)"

    P_A, P_B, P = normalizar(C_A), normalizar(C_B), normalizar(C_es)
    for M in (P_A, P_B):
        verificar_estocastica(M, tol=1e-12)

    # Teste de homogeneidade G², por duas implementações independentes
    G2, gl = estatistica_G2([C_A, C_B])
    G2_sp, gl_sp = estatistica_G2_scipy([C_A, C_B])
    assert abs(G2 - G2_sp) < 1e-8, f"G² diverge entre implementações: {G2} vs {G2_sp}"
    assert gl == gl_sp, f"Graus de liberdade divergem: {gl} vs {gl_sp}"
    critico = float(chi2.ppf(0.95, gl))      # quantil 0,95 da qui-quadrado
    p_valor = float(chi2.sf(G2, gl))

    # Matriz anual: 26 semanas com a regra A seguidas de 26 com a regra B (Proposição 1: estocástica)
    A = potencia_quadrados_sucessivos(P_A, N_SEMANAS) @ potencia_quadrados_sucessivos(P_B, N_SEMANAS)
    verificar_estocastica(A, tol=1e-10)
    pi_comum = pi_sistema_linear(P)
    pi_anual = pi_sistema_linear(A)                                       # início do semestre A (SE 1)
    pi_meio_ano = pi_anual @ potencia_quadrados_sucessivos(P_A, N_SEMANAS)  # início do semestre B (SE 27)

    # Saídas
    for nome, M, casas in [("C_A", C_A, None), ("C_B", C_B, None), ("P_A", P_A, 6),
                           ("P_B", P_B, 6), ("A_anual", A, 6)]:
        df_m = pd.DataFrame(M, index=ROTULOS, columns=ROTULOS)
        (df_m if casas is None else df_m.round(casas)).to_csv(dir_tabelas / f"e8a_{nome}.csv")

    pd.DataFrame([{
        "G2": round(G2, 6),
        "G2_scipy": round(G2_sp, 6),
        "graus_liberdade": gl,
        "critico_qui2_95": round(critico, 6),
        "p_valor": p_valor,
        "rejeita_homogeneidade": bool(G2 > critico),
        "n_transicoes_A": int(C_A.sum()),
        "n_transicoes_B": int(C_B.sum()),
    }]).to_csv(dir_tabelas / "e8a_teste_G2.csv", index=False)

    linhas_pi = []
    for nome, vetor in [("pi_comum (P do ES)", pi_comum),
                        ("pi_anual em SE 1 (A = P_A^26 P_B^26)", pi_anual),
                        ("pi_anual em SE 27", pi_meio_ano)]:
        linha = {"distribuicao": nome}
        linha.update({f"pi_{j + 1}": round(float(vetor[j]), 6) for j in range(4)})
        linha["dif_L1_vs_pi_comum"] = round(float(np.abs(vetor - pi_comum).sum()), 6)
        linhas_pi.append(linha)
    pd.DataFrame(linhas_pi).to_csv(dir_tabelas / "e8a_pi_anual.csv", index=False)


# [IA] Claude (Anthropic, Opus 5.5) - 04/12/2026 - Parte (b) da Etapa 8 desenvolvida com o auxílio de
# inteligência artificial, para dar mais agilidade à produção do trabalho: cadeia de 2ª ordem de Serra
# como cadeia de 1ª ordem em 16 estados, comparação das ordens 1 e 2 pelo BIC e distribuição
# estacionária de 16 estados com suas marginais.
GEOCODE_SERRA = 3205002
PARES = [f"({i},{j})" for i in range(1, 5) for j in range(1, 5)]


def verificar_estrutura_16(P16: np.ndarray) -> None:
    """Verificação obrigatória: linhas estocásticas e só transições (i, j) -> (j, k)."""
    verificar_estocastica(P16, tol=1e-12)
    for i in range(1, 5):
        for j in range(1, 5):
            for l in range(1, 5):
                for k in range(1, 5):
                    if l != j:
                        assert P16[indice_par(i, j), indice_par(l, k)] == 0.0,                             f"Transição proibida ({i},{j}) -> ({l},{k})"


def parte_b(dir_raw: pathlib.Path, dir_tabelas: pathlib.Path) -> None:
    """(b) Ordem da cadeia em Serra."""
    df = carregar_serie_ordenada(dir_raw / f"{GEOCODE_SERRA}.csv")
    N = contar_triplas(df["nivel"], df["data_dt"])
    P1 = estimar_P(ler_contagens(dir_tabelas / "e2_C_serra.csv"))

    P16, sem_dados = matriz_segunda_ordem(N, P1)
    verificar_estrutura_16(P16)

    # Comparação das ordens pelo BIC, nas mesmas n transições (as que têm semana anterior)
    n = int(N.sum())
    ll1, k1 = loglik_ordem1(N)
    ll2, k2 = loglik_ordem2(N)
    linhas_bic = []
    for ordem, ll, k_pos, k_cheio in [(1, ll1, k1, 4 * 3), (2, ll2, k2, 16 * 3)]:
        linhas_bic.append({
            "ordem": ordem,
            "n_transicoes": n,
            "log_verossimilhanca": round(ll, 6),
            "k_parametros_livres": k_pos,
            "BIC": round(bic(ll, k_pos, n), 6),
            "k_parametros_todos": k_cheio,
            "BIC_k_todos": round(bic(ll, k_cheio, n), 6),
        })
    df_bic = pd.DataFrame(linhas_bic)
    df_bic["melhor_pelo_BIC"] = df_bic["BIC"] == df_bic["BIC"].min()
    df_bic.to_csv(dir_tabelas / "e8b_bic_serra.csv", index=False)

    # Distribuição estacionária de 16 estados por dois caminhos e marginais
    pi16 = pi_sistema_linear(P16)
    pi16_eig = pi_autovetor(P16)
    dif = float(np.max(np.abs(pi16 - pi16_eig)))
    assert dif < 1e-10, f"π de 16 estados diverge entre métodos: {dif:.2e}"
    marg_ontem, marg_hoje = marginais_pares(pi16)
    pi4 = pi_sistema_linear(P1)

    pd.DataFrame(P16, index=PARES, columns=PARES).round(6).to_csv(dir_tabelas / "e8b_P16_serra.csv")
    pd.DataFrame({"par": PARES, "pi16": np.round(pi16, 6)}).to_csv(
        dir_tabelas / "e8b_pi16_serra.csv", index=False)

    linhas_marg = []
    for nome, v in [("marginal de X_t (pi16)", marg_hoje), ("marginal de X_(t-1) (pi16)", marg_ontem),
                    ("pi de 4 estados (1a ordem, Etapa 3)", pi4)]:
        linha = {"distribuicao": nome}
        linha.update({f"pi_{j + 1}": round(float(v[j]), 6) for j in range(4)})
        linha["dif_L1_vs_pi4"] = round(float(np.abs(v - pi4).sum()), 6)
        linhas_marg.append(linha)
    pd.DataFrame(linhas_marg).to_csv(dir_tabelas / "e8b_marginais_serra.csv", index=False)

    pd.DataFrame([{
        "pares_sem_dados_usam_1a_ordem": "; ".join(f"({i},{j})" for i, j in sem_dados) or "nenhum",
        "residuo_pi16": residuo_estacionario(P16, pi16),
        "dif_pi16_sistema_vs_autovetor": dif,
    }]).to_csv(dir_tabelas / "e8b_verificacoes_serra.csv", index=False)
# [/IA]


# [IA] Claude (Anthropic, Opus 5.5) - 05/12/2026 - Parte (c) da Etapa 8 desenvolvida com o auxílio de
# inteligência artificial, para dar mais agilidade à produção do trabalho: π4, |λ2| e m14 para todos os
# municípios elegíveis, gráfico de π4 contra a população do Censo 2022 (IBGE, cópia congelada) e
# tabela dos dez maiores π4.
GEOCODE_LINHARES = 3203205
MIN_SEMANAS_POR_NIVEL = 5
MIN_TRANSICOES = 400


def carregar_populacao(dir_ibge: pathlib.Path) -> dict[int, tuple[str, int]]:
    """Lê a população do Censo 2022 congelada, conferindo antes o SHA-256 com o manifesto."""
    arquivo = dir_ibge / "censo2022_populacao_es.json"
    linhas = (dir_ibge / "MANIFEST_populacao.txt").read_text(encoding="utf-8").splitlines()
    hash_manifesto = linhas[-1].rsplit(",", 1)[1].strip()
    assert hashlib.sha256(arquivo.read_bytes()).hexdigest() == hash_manifesto,         "Hash da população do IBGE difere do manifesto"

    series = json.loads(arquivo.read_bytes())[0]["resultados"][0]["series"]
    return {int(s["localidade"]["id"]): (s["localidade"]["nome"].replace(" - ES", ""),
                                         int(s["serie"]["2022"])) for s in series}


def metricas_municipio(caminho: pathlib.Path) -> dict:
    """π4, |λ2|, m14 e o menor k com P^k > 0 a partir da série de um município."""
    df = carregar_serie_ordenada(caminho)
    C = contar_transicoes(df["nivel"], df["data_dt"])
    P = C / C.sum(axis=1, keepdims=True)
    verificar_estocastica(P, tol=1e-12)
    pi = pi_sistema_linear(P)
    return {
        "n_transicoes_contadas": int(C.sum()),
        "pi_4": float(pi[3]),
        "abs_lambda2": float(np.abs(autovalores_ordenados(P)[1])),
        "m14_semanas": float(matriz_primeira_passagem_sistemas(P)[0, 3]),
        "menor_k_positivo": menor_k_positivo(P),
        "residuo_pi": residuo_estacionario(P, pi),
    }


def plotar_pi4_populacao(df: pd.DataFrame, caminho: pathlib.Path) -> None:
    """π4 contra a população (escala log), destacando Serra e Linhares por marcador."""
    fig, ax = plt.subplots(figsize=(8, 5))
    outros = df[~df["geocode"].isin([GEOCODE_SERRA, GEOCODE_LINHARES])]
    ax.scatter(outros["populacao_2022"], outros["pi_4"], facecolors="white", edgecolors="black",
               s=35, label="Demais municípios elegíveis")
    for geocode, marcador, rotulo in [(GEOCODE_SERRA, "s", "Serra"), (GEOCODE_LINHARES, "^", "Linhares")]:
        m = df[df["geocode"] == geocode].iloc[0]
        ax.scatter(m["populacao_2022"], m["pi_4"], marker=marcador, color="black", s=90, label=rotulo)
        ax.annotate(rotulo, (m["populacao_2022"], m["pi_4"]), xytext=(8, 4),
                    textcoords="offset points", fontsize=9)
    ax.set_xscale("log")
    ax.set_xlabel("População residente — Censo 2022 (IBGE), escala log")
    ax.set_ylabel("π₄ (fração de longo prazo em nível 4)")
    ax.set_title(f"π₄ contra a população — {len(df)} municípios elegíveis do ES")
    ax.grid(True, which="both", linestyle=":", alpha=0.4)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(caminho, dpi=300)
    plt.close(fig)


def parte_c(dir_raw: pathlib.Path, dir_tabelas: pathlib.Path, dir_figuras: pathlib.Path,
            dir_ibge: pathlib.Path) -> None:
    """(c) Todos os municípios elegíveis."""
    populacao = carregar_populacao(dir_ibge)
    aud = pd.read_csv(dir_tabelas / "e1_auditoria.csv")
    colunas_nivel = [f"semanas_nivel_{k}" for k in range(1, 5)]

    linhas = []
    for _, r in aud.iterrows():
        geocode = int(r["geocode"])
        nome, pop = populacao[geocode]
        elegivel = bool(r[colunas_nivel].min() >= MIN_SEMANAS_POR_NIVEL
                        and r["transicoes_validas"] >= MIN_TRANSICOES)
        linha = {"geocode": geocode, "municipio": nome, "populacao_2022": pop,
                 "transicoes_validas": int(r["transicoes_validas"]),
                 "min_semanas_por_nivel": int(r[colunas_nivel].min()), "elegivel": elegivel}
        if elegivel:
            met = metricas_municipio(dir_raw / f"{geocode}.csv")
            # Verificação: a contagem reproduz as transições válidas da auditoria da Etapa 1
            assert met["n_transicoes_contadas"] == linha["transicoes_validas"], f"Contagem difere em {nome}"
            linha.update(met)
        linhas.append(linha)

    df = pd.DataFrame(linhas)
    assert df.loc[df["geocode"].isin([GEOCODE_SERRA, GEOCODE_LINHARES]), "elegivel"].all(),         "Serra e Linhares precisam ser elegíveis"
    df.round(6).to_csv(dir_tabelas / "e8c_municipios.csv", index=False)

    elegiveis = df[df["elegivel"]].copy()
    elegiveis.nlargest(10, "pi_4")[["municipio", "geocode", "populacao_2022", "pi_4",
                                    "transicoes_validas", "abs_lambda2", "m14_semanas"]]         .round(6).to_csv(dir_tabelas / "e8c_top10_pi4.csv", index=False)
    plotar_pi4_populacao(elegiveis, dir_figuras / "e8c_pi4_vs_populacao.png")
# [/IA]


def executar_etapa8() -> None:
    raiz = pathlib.Path(__file__).resolve().parent.parent
    dir_raw = raiz / "data" / "raw"
    dir_tabelas = raiz / "results" / "tabelas"
    dir_figuras = raiz / "results" / "figuras"
    dir_tabelas.mkdir(parents=True, exist_ok=True)
    dir_figuras.mkdir(parents=True, exist_ok=True)

    parte_a(dir_raw, dir_tabelas)
    parte_b(dir_raw, dir_tabelas)
    parte_c(dir_raw, dir_tabelas, dir_figuras, raiz / "data" / "ibge")


if __name__ == "__main__":
    executar_etapa8()
# [/IA]
