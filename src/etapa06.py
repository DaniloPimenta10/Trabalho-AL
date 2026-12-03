# [IA] Claude (Anthropic, Opus 5.5) - 03/12/2026 - Script da Etapa 6, partes (a) e (b), desenvolvido
# com o auxílio de inteligência artificial, para dar mais agilidade à produção do trabalho: tempo
# até o primeiro vermelho (nível 4 absorvente) e probabilidade de chegar ao vermelho antes de
# voltar ao verde (B = N R, com transientes {2, 3} e absorventes {1, 4}).
"""Etapa 6: quando o amarelo acende, o vermelho virá? (cadeia absorvente)"""
import pathlib

import numpy as np
import pandas as pd

from etapa03 import estimar_P, ler_contagens
from markov import (
    decompor_absorvente,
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


def executar_etapa6() -> None:
    raiz = pathlib.Path(__file__).resolve().parent.parent
    dir_tabelas = raiz / "results" / "tabelas"

    linhas_a, linhas_b = [], []
    for slug, nome in CENARIOS:
        P = estimar_P(ler_contagens(dir_tabelas / f"e2_C_{slug}.csv"))
        verificar_estocastica(P, tol=1e-12)

        la, N_a = parte_a(P, nome)
        linhas_a.extend(la)
        rotulos = ["nivel_1", "nivel_2", "nivel_3"]
        pd.DataFrame(N_a, index=rotulos, columns=rotulos).round(6).to_csv(
            dir_tabelas / f"e6_N_vermelho_{slug}.csv"
        )

        linhas_b.extend(parte_b(P, nome))

    pd.DataFrame(linhas_a).to_csv(dir_tabelas / "e6_tempo_ate_vermelho.csv", index=False)
    pd.DataFrame(linhas_b).to_csv(dir_tabelas / "e6_B_verde_vermelho.csv", index=False)


if __name__ == "__main__":
    executar_etapa6()
# [/IA]
