# [IA] Claude (Anthropic, Sonnet 5.5) - 30/11/2026 - Testes desenvolvidos com o auxílio de
# inteligência artificial, para dar mais agilidade à produção do trabalho: distribuição
# estacionária (sistema linear e potências) com a matriz fictícia P_ref e a Tabela 1 do enunciado.
import pathlib
import sys

import numpy as np
import pytest

# Permite importar src/markov.py ao rodar `pytest` na raiz do repositório.
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))

from markov import (  # noqa: E402
    autovalores_ordenados,
    condicao_1,
    erro_convergencia,
    limite_wielandt,
    meia_vida,
    menor_k_positivo,
    pi_autovetor,
    pi_potencias,
    potencia_diagonalizacao,
    potencia_quadrados_sucessivos,
    pi_sistema_linear,
    residuo_estacionario,
    verificar_estocastica,
)

# Matriz de conferência do enunciado (Seção 6).
P_REF = np.array([
    [0.90, 0.08, 0.02, 0.00],
    [0.20, 0.65, 0.13, 0.02],
    [0.05, 0.15, 0.65, 0.15],
    [0.00, 0.05, 0.20, 0.75],
])

# Valor de conferência da Tabela 1.
PI_REF = np.array([0.498970, 0.205954, 0.174125, 0.120951])


def test_p_ref_e_estocastica():
    verificar_estocastica(P_REF)  # P >= 0 e P1 = 1


def test_pi_tabela1():
    pi = pi_sistema_linear(P_REF)
    assert np.allclose(pi, PI_REF, atol=1e-6)


def test_pi_e_distribuicao_e_estacionaria():
    pi = pi_sistema_linear(P_REF)
    assert pi.sum() == pytest.approx(1.0, abs=1e-12)
    assert np.all(pi >= 0)
    assert residuo_estacionario(P_REF, pi) < 1e-12  # πP = π


def test_exemplo_pequeno_a_mao():
    # Conta feita à mão: π = (5/6, 1/6).
    P = np.array([[0.9, 0.1], [0.5, 0.5]])
    assert np.allclose(pi_sistema_linear(P), [5 / 6, 1 / 6], atol=1e-12)


@pytest.mark.parametrize("inicio", [
    [1.0, 0.0, 0.0, 0.0],      # e1
    [0.0, 0.0, 0.0, 1.0],      # e4
    [0.25, 0.25, 0.25, 0.25],  # uniforme
])
def test_potencias_concorda_com_sistema_linear(inicio):
    # Dois caminhos independentes para o mesmo π, a partir de qualquer início.
    pi_sis = pi_sistema_linear(P_REF)
    pi_pot, iteracoes = pi_potencias(P_REF, np.array(inicio))
    assert np.allclose(pi_pot, pi_sis, atol=1e-10)
    assert iteracoes > 0


def test_autovetor_concorda_com_sistema_linear():
    # Terceiro caminho independente: autovetor à esquerda de λ = 1.
    assert np.allclose(pi_autovetor(P_REF), pi_sistema_linear(P_REF), atol=1e-10)
    assert np.allclose(pi_autovetor(P_REF), PI_REF, atol=1e-6)


def test_menor_k_positivo_tabela1():
    assert menor_k_positivo(P_REF) == 2           # Tabela 1
    assert menor_k_positivo(P_REF) <= limite_wielandt(4)


def test_limite_wielandt():
    assert limite_wielandt(4) == 10               # (4-1)^2 + 1


def test_matriz_nao_primitiva_devolve_none():
    # Estados absorventes: P^k nunca fica toda positiva.
    P = np.array([[1.0, 0.0], [0.0, 1.0]])
    assert menor_k_positivo(P, k_max=20) is None


def test_autovalores_tabela1():
    w = autovalores_ordenados(P_REF)
    assert np.allclose(np.abs(w), [1, 0.869971, 0.618816, 0.461213], atol=1e-6)


def test_meia_vida_tabela1():
    abs_l2 = abs(autovalores_ordenados(P_REF)[1])
    assert meia_vida(abs_l2) == pytest.approx(4.976086, abs=1e-6)


def test_p4_e_distancia_a_pi_tabela1():
    # e1 P^4 e ||e1 P^20 - π||_1 da Tabela 1
    assert np.allclose(potencia_quadrados_sucessivos(P_REF, 4)[0],
                       [0.728667, 0.172331, 0.077617, 0.021385], atol=1e-6)
    e1P20 = potencia_quadrados_sucessivos(P_REF, 20)[0]
    assert np.linalg.norm(e1P20 - PI_REF, 1) == pytest.approx(0.045556, abs=1e-6)


def test_quadrados_sucessivos_concorda_com_diagonalizacao_e_numpy():
    # Três caminhos para P^52: quadrados sucessivos, V Λ^52 V^-1 e numpy.linalg.matrix_power.
    P52_quad = potencia_quadrados_sucessivos(P_REF, 52)
    P52_diag, _, _ = potencia_diagonalizacao(P_REF, 52)
    assert np.allclose(P52_quad, P52_diag, atol=1e-10)
    assert np.allclose(P52_quad, np.linalg.matrix_power(P_REF, 52), atol=1e-12)


def test_potencia_zero_e_um():
    assert np.allclose(potencia_quadrados_sucessivos(P_REF, 0), np.eye(4))
    assert np.allclose(potencia_quadrados_sucessivos(P_REF, 1), P_REF)


def test_potencia_e_estocastica():
    verificar_estocastica(potencia_quadrados_sucessivos(P_REF, 52), tol=1e-10)


def test_traco_e_determinante_tabela1():
    w = autovalores_ordenados(P_REF)
    assert abs(w.sum() - np.trace(P_REF)) < 1e-10
    assert abs(np.prod(w) - np.linalg.det(P_REF)) < 1e-10


def test_condicao_de_V_finita_e_maior_que_um():
    _, _, V = potencia_diagonalizacao(P_REF, 2)
    kappa = condicao_1(V)
    assert np.isfinite(kappa) and kappa >= 1.0


def test_erro_de_convergencia_decai():
    erros = erro_convergencia(P_REF, PI_REF, 40)
    assert erros.shape == (41, 4)
    assert np.all(erros[40] < erros[0])


def test_sistema_original_e_singular():
    # (Pᵀ - I) tem posto n-1: é por isso que precisamos trocar uma equação.
    assert np.linalg.matrix_rank(P_REF.T - np.eye(4)) == 3
# [/IA]
