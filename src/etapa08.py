# [IA] Claude (Anthropic, Opus 5.5) - 04/12/2026 - Script da Etapa 8, parte (a), desenvolvido com o
# auxílio de inteligência artificial, para dar mais agilidade à produção do trabalho: sazonalidade no
# ES agregado (P_A e P_B por semestre epidemiológico), teste de homogeneidade G² por duas
# implementações e matriz anual A = P_A^26 P_B^26 com sua distribuição estacionária.
"""Etapa 8: a dinâmica é a mesma em toda parte e em todo tempo?"""
import pathlib

import numpy as np
import pandas as pd
from scipy.stats import chi2

from etapa03 import ler_contagens
from etapa05 import carregar_serie_ordenada
from markov import (
    contar_transicoes_sazonais,
    estatistica_G2,
    estatistica_G2_scipy,
    pi_sistema_linear,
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


def executar_etapa8() -> None:
    raiz = pathlib.Path(__file__).resolve().parent.parent
    dir_raw = raiz / "data" / "raw"
    dir_tabelas = raiz / "results" / "tabelas"
    dir_tabelas.mkdir(parents=True, exist_ok=True)

    parte_a(dir_raw, dir_tabelas)


if __name__ == "__main__":
    executar_etapa8()
# [/IA]
