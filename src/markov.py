# [IA] Claude (Anthropic, Sonnet 5.5) - 30/11/2026 - Módulo desenvolvido com o auxílio de
# inteligência artificial, para dar mais agilidade à produção do trabalho: distribuição
# estacionária por sistema linear (Etapa 3, método i), por método das potências (método ii),
# resíduo e checagem de matriz estocástica.
"""Funções de cadeias de Markov usadas nas etapas do trabalho.

Convenção: distribuições são vetores-LINHA e P[i, j] = Pr(X_{t+1} = j | X_t = i).
"""
import numpy as np


def verificar_estocastica(P: np.ndarray, tol: float = 1e-12) -> None:
    """Confere que P é quadrada, P >= 0 e P·1 = 1 (cada linha soma 1)."""
    P = np.asarray(P, dtype=float)
    if P.ndim != 2 or P.shape[0] != P.shape[1]:
        raise ValueError("P deve ser uma matriz quadrada.")
    if np.any(P < -tol):
        raise ValueError("P possui entradas negativas.")
    if not np.allclose(P.sum(axis=1), 1.0, atol=tol):
        raise ValueError(f"As linhas de P não somam 1: {P.sum(axis=1)}")


def pi_sistema_linear(P: np.ndarray) -> np.ndarray:
    """Distribuição estacionária π por sistema linear com normalização.

    Ideia matemática:
      π P = π   <=>   (Pᵀ - I) πᵀ = 0.
    Esse sistema homogêneo é SINGULAR: como cada linha de P soma 1, as linhas de
    (Pᵀ - I) somam zero e são linearmente dependentes (posto n-1). Há infinitas
    soluções, todas múltiplas entre si.
    Para escolher a que é distribuição de probabilidade, substituímos UMA equação
    (a última, que é redundante) pela normalização  π1 + ... + πn = 1.
    O sistema A πᵀ = b fica com solução única quando P tem uma única classe
    recorrente (por exemplo, quando P é primitiva).

    numpy.linalg.solve resolve A x = b por fatoração LU com pivotamento parcial
    (eliminação gaussiana organizada).
    """
    P = np.asarray(P, dtype=float)
    n = P.shape[0]

    A = P.T - np.eye(n)   # (Pᵀ - I), singular
    b = np.zeros(n)       # lado direito do sistema homogêneo

    A[-1, :] = 1.0        # troca a última equação por: soma de π = 1
    b[-1] = 1.0

    return np.linalg.solve(A, b)


def pi_potencias(P: np.ndarray, pi0: np.ndarray, tol: float = 1e-12,
                 max_iter: int = 1_000_000) -> tuple[np.ndarray, int]:
    """Distribuição estacionária pelo método das potências (laço explícito).

    Ideia matemática: π(k+1) = π(k) P, logo π(k) = π(0) P^k.
    Se P é primitiva (Perron-Frobenius), π(k) -> π para QUALQUER π(0).
    Critério de parada: ||π(k+1) - π(k)||_1 < tol.
    O erro cai como |λ2|^k, então o número de iterações cresce quando |λ2| se
    aproxima de 1 (convergência lenta).

    Retorna (π, número de iterações).
    """
    P = np.asarray(P, dtype=float)
    pi = np.asarray(pi0, dtype=float).copy()

    for k in range(1, max_iter + 1):
        pi_novo = pi @ P                              # um passo da cadeia
        if np.linalg.norm(pi_novo - pi, ord=1) < tol:  # critério de parada em norma L1
            return pi_novo, k
        pi = pi_novo

    raise RuntimeError(f"Método das potências não convergiu em {max_iter} iterações.")


def residuo_estacionario(P: np.ndarray, pi: np.ndarray) -> float:
    """Resíduo ||π P - π||_1. Para um π correto deve ficar perto de 1e-16."""
    return float(np.linalg.norm(pi @ P - pi, ord=1))
# [/IA]
