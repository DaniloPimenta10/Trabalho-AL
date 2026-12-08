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


# [IA] Claude (Anthropic, Opus 5.5) - 03/12/2026 - Testes da Etapa 5 desenvolvidos com o auxílio de
# inteligência artificial, para dar mais agilidade à produção do trabalho: m14, m41 e Kac da
# Tabela 1, concordância entre os dois métodos de M e extração de corridas/passagens em séries
# pequenas construídas à mão.
import pandas as pd  # noqa: E402

from etapa05 import extrair_corridas_nao_censuradas, extrair_tempos_primeira_passagem  # noqa: E402
from markov import (  # noqa: E402
    matriz_primeira_passagem_fundamental,
    matriz_primeira_passagem_sistemas,
    permanencia_media_teorica,
)


def test_m14_m41_tabela1():
    M = matriz_primeira_passagem_sistemas(P_REF)
    assert M[0, 3] == pytest.approx(46.873065, abs=1e-6)   # m14
    assert M[3, 0] == pytest.approx(17.035647, abs=1e-6)   # m41


def test_formula_de_kac_tabela1():
    # m_jj = 1 / π_j (tempo médio de retorno)
    M = matriz_primeira_passagem_sistemas(P_REF)
    assert np.allclose(np.diag(M), [2.004128, 4.855455, 5.743011, 8.267802], atol=1e-6)
    assert np.allclose(np.diag(M), 1.0 / pi_sistema_linear(P_REF), atol=1e-10)


def test_M_sistemas_concorda_com_matriz_fundamental():
    # Dois caminhos independentes para M: sistemas 3x3 e Z = (I - P + 1π)^-1.
    M_sis = matriz_primeira_passagem_sistemas(P_REF)
    M_fun = matriz_primeira_passagem_fundamental(P_REF)
    assert np.allclose(M_sis, M_fun, atol=1e-10)


def test_M_satisfaz_equacao_de_primeiro_passo():
    # m_ij = 1 + Σ_{k≠j} p_ik m_kj, para todo i, j (equação (2) do enunciado).
    M = matriz_primeira_passagem_sistemas(P_REF)
    for i in range(4):
        for j in range(4):
            soma = sum(P_REF[i, k] * M[k, j] for k in range(4) if k != j)
            assert M[i, j] == pytest.approx(1.0 + soma, abs=1e-10)


def test_permanencia_media_teorica():
    # 1 / (1 - p_ii): p11 = 0,90 -> 10 semanas; p44 = 0,75 -> 4 semanas.
    assert np.allclose(permanencia_media_teorica(P_REF),
                       [10.0, 1 / 0.35, 1 / 0.35, 4.0], atol=1e-12)


def _serie(niveis, datas):
    """Monta uma série semanal pequena no formato usado em etapa05."""
    return pd.DataFrame({"data_dt": pd.to_datetime(datas), "nivel": niveis})


def test_corridas_nao_censuradas_com_lacuna():
    # Bloco 1 (semanas consecutivas): 1 1 | 2 2 2 | 1   -> só a corrida interna de nível 2 (3 semanas)
    # Lacuna de 2 semanas
    # Bloco 2: 3 3 | 4 4 | 1                            -> só a corrida interna de nível 4 (2 semanas)
    datas = (pd.date_range("2020-01-05", periods=6, freq="7D").tolist()
             + pd.date_range("2020-03-01", periods=5, freq="7D").tolist())
    niveis = [1, 1, 2, 2, 2, 1, 3, 3, 4, 4, 1]
    corridas = extrair_corridas_nao_censuradas(_serie(niveis, datas))
    assert corridas == {1: [], 2: [3], 3: [], 4: [2]}


def test_primeira_passagem_empirica_a_mao():
    # 1 2 1 3 4: saindo da semana 0 chega ao 4 em 4 passos; saindo da semana 2, em 2 passos.
    datas = pd.date_range("2020-01-05", periods=5, freq="7D")
    tempos = extrair_tempos_primeira_passagem(_serie([1, 2, 1, 3, 4], datas), origem=1, destino=4)
    assert tempos == [4, 2]


def test_primeira_passagem_nao_atravessa_lacuna():
    # 1 2 | lacuna | 4: a trajetória é censurada e descartada.
    datas = pd.to_datetime(["2020-01-05", "2020-01-12", "2020-02-02"])
    assert extrair_tempos_primeira_passagem(_serie([1, 2, 4], datas), origem=1, destino=4) == []
# [/IA]


# [IA] Claude (Anthropic, Opus 5.5) - 03/12/2026 - Testes da Etapa 6, partes (a) e (b), desenvolvidos
# com o auxílio de inteligência artificial, para dar mais agilidade à produção do trabalho: t,
# variância e B da Tabela 1, B·1 = 1 e concordância entre inversa e sistema linear.
from markov import (  # noqa: E402
    decompor_absorvente,
    matriz_fundamental_absorvente,
    prob_absorcao,
    prob_absorcao_sistema,
    tempo_absorcao,
    tempo_absorcao_sistema,
    variancia_absorcao,
)


def _absorvente_vermelho():
    Q, R = decompor_absorvente(P_REF, [0, 1, 2], [3])
    return Q, R, matriz_fundamental_absorvente(Q)


def _absorvente_verde_vermelho():
    Q, R = decompor_absorvente(P_REF, [1, 2], [0, 3])
    return Q, R, matriz_fundamental_absorvente(Q)


def test_decomposicao_Q_R():
    Q, R = decompor_absorvente(P_REF, [1, 2], [0, 3])
    assert np.allclose(Q, [[0.65, 0.13], [0.15, 0.65]])
    assert np.allclose(R, [[0.20, 0.02], [0.05, 0.15]])


def test_tempo_ate_vermelho_tabela1():
    _, _, N = _absorvente_vermelho()
    assert np.allclose(tempo_absorcao(N), [46.873065, 39.473684, 26.470588], atol=1e-6)


def test_variancia_tempo_ate_vermelho_tabela1():
    _, _, N = _absorvente_vermelho()
    t = tempo_absorcao(N)
    assert np.allclose(variancia_absorcao(N, t), [1788.363542, 1732.320352, 1427.271899], atol=1e-6)


def test_tempo_inversa_concorda_com_sistema():
    Q, _, N = _absorvente_vermelho()
    assert np.allclose(tempo_absorcao(N), tempo_absorcao_sistema(Q), atol=1e-10)


def test_tempo_ate_vermelho_igual_m_i4():
    # Saindo do nível i, o tempo até a absorção no 4 é o tempo de primeira passagem m_i4.
    _, _, N = _absorvente_vermelho()
    M = matriz_primeira_passagem_sistemas(P_REF)
    assert np.allclose(tempo_absorcao(N), M[:3, 3], atol=1e-10)


def test_B_tabela1():
    _, R, N = _absorvente_verde_vermelho()
    B = prob_absorcao(N, R)
    assert np.allclose(B[0], [0.742718, 0.257282], atol=1e-6)   # saindo do nível 2
    assert np.allclose(B[1], [0.461165, 0.538835], atol=1e-6)   # saindo do nível 3


def test_B_linhas_somam_um():
    _, R, N = _absorvente_verde_vermelho()
    assert np.allclose(prob_absorcao(N, R).sum(axis=1), 1.0, atol=1e-12)   # B·1 = 1


def test_B_inversa_concorda_com_sistema():
    Q, R, N = _absorvente_verde_vermelho()
    assert np.allclose(prob_absorcao(N, R), prob_absorcao_sistema(Q, R), atol=1e-10)


def test_N_conta_visitas_exemplo_a_mao():
    # Um único transiente que fica parado com prob. 0,5: N = 1/(1-0,5) = 2 visitas esperadas.
    assert np.allclose(matriz_fundamental_absorvente(np.array([[0.5]])), [[2.0]])
# [/IA]


# [IA] Claude (Anthropic, Opus 5.5) - 03/12/2026 - Testes da Etapa 6, partes (c) e (d), desenvolvidos
# com o auxílio de inteligência artificial, para dar mais agilidade à produção do trabalho:
# episódios em séries construídas à mão, intervalo de Wilson e convergência da série de Neumann.
from etapa06 import extrair_episodios  # noqa: E402
from markov import (  # noqa: E402
    erros_serie_neumann,
    intervalo_wilson,
    menor_m_norma_inf_menor_que_1,
)


def test_episodios_a_mao():
    # 1 2 3 4 | 1 2 1 | 1 2 2 -> fim da série
    # episódio 1: 1->2, 3, 4  => termina no 4
    # episódio 2: 1->2, 1     => termina no 1
    # episódio 3: 1->2, 2, fim => censurado
    niveis = [1, 2, 3, 4, 1, 2, 1, 1, 2, 2]
    datas = pd.date_range("2020-01-05", periods=len(niveis), freq="7D")
    assert extrair_episodios(_serie(niveis, datas)) == {
        "terminou_4": 1, "terminou_1": 1, "censurado": 1}


def test_episodio_nao_atravessa_lacuna():
    # 1 2 | lacuna | 4: a lacuna censura o episódio; o 4 depois dela não conta.
    datas = pd.to_datetime(["2020-01-05", "2020-01-12", "2020-02-09"])
    assert extrair_episodios(_serie([1, 2, 4], datas)) == {
        "terminou_4": 0, "terminou_1": 0, "censurado": 1}


def test_entrada_em_2_vindo_de_3_nao_inicia_episodio():
    datas = pd.date_range("2020-01-05", periods=3, freq="7D")
    assert extrair_episodios(_serie([3, 2, 4], datas)) == {
        "terminou_4": 0, "terminou_1": 0, "censurado": 0}


def test_intervalo_wilson():
    inf, sup = intervalo_wilson(50, 100)
    assert inf == pytest.approx(0.403832, abs=1e-6)   # valor conhecido para 50/100
    assert sup == pytest.approx(0.596168, abs=1e-6)
    inf0, sup0 = intervalo_wilson(0, 10)              # continua dentro de [0, 1]
    assert inf0 == pytest.approx(0.0, abs=1e-12) and 0 < sup0 < 1


def test_neumann_converge_para_N_tabela1():
    Q, _, N = _absorvente_vermelho()
    erros = erros_serie_neumann(Q, [10, 100, 1000, 5000])
    assert erros[10] > erros[100] > erros[1000]       # erro decresce com K
    assert erros[5000] < 1e-10                        # soma parcial -> (I - Q)^-1


def test_neumann_exemplo_a_mao():
    # Q = [[0,5]]: S_2 = 1 + 0,5 + 0,25 = 1,75 e N = 2, erro = 0,25.
    assert erros_serie_neumann(np.array([[0.5]]), [2])[2] == pytest.approx(0.25)


def test_hipotese_proposicao_4():
    Q, _, _ = _absorvente_vermelho()
    m = menor_m_norma_inf_menor_que_1(Q)
    assert m is not None
    assert np.linalg.norm(np.linalg.matrix_power(Q, m), np.inf) < 1
# [/IA]


# [IA] Claude (Anthropic, Opus 5.5) - 03/12/2026 - Testes da Etapa 7, parte 1, desenvolvidos com o
# auxílio de inteligência artificial, para dar mais agilidade à produção do trabalho: contagem de
# transições em série pequena com lacuna construída à mão, filtro de treino, previsão e pontuações.
from markov import (  # noqa: E402
    contar_transicoes,
    pontuacao_brier,
    pontuacao_log,
    prever_markov,
)


def test_contagem_transicoes_com_lacuna_a_mao():
    # Semanas: 1 1 2 | lacuna | 2 4 4
    # Transições válidas: 1->1, 1->2 (antes da lacuna) e 2->4, 4->4 (depois). A transição 2->2
    # que "atravessaria" a lacuna NÃO conta. Total: 4 transições.
    datas = (pd.date_range("2020-01-05", periods=3, freq="7D").tolist()
             + pd.date_range("2020-02-16", periods=3, freq="7D").tolist())
    C = contar_transicoes([1, 1, 2, 2, 4, 4], datas)
    esperado = np.zeros((4, 4), dtype=int)
    esperado[0, 0] = esperado[0, 1] = esperado[1, 3] = esperado[3, 3] = 1
    assert np.array_equal(C, esperado)
    assert C.sum() == 4


def test_contagem_ignora_nivel_ausente():
    datas = pd.date_range("2020-01-05", periods=3, freq="7D")
    assert contar_transicoes([1, np.nan, 2], datas).sum() == 0


def test_contagem_respeita_ano_maximo_do_treino():
    # 2022 -> 2022 entra; 2022 -> 2023 e 2023 -> 2023 ficam fora do treino.
    datas = pd.date_range("2022-12-18", periods=4, freq="7D")
    anos = [2022, 2022, 2023, 2023]
    C = contar_transicoes([1, 2, 3, 4], datas, ano_max=2022, anos=anos)
    assert C.sum() == 1 and C[0, 1] == 1


def test_previsao_markov_e_linha_de_P_h():
    p = prever_markov(P_REF, 1, 4)
    assert np.allclose(p, [0.728667, 0.172331, 0.077617, 0.021385], atol=1e-6)  # e1 P^4, Tabela 1
    assert p.sum() == pytest.approx(1.0, abs=1e-12)
    assert np.allclose(prever_markov(P_REF, 3, 1), P_REF[2])                       # h = 1: linha de P


def test_brier_a_mao():
    # Previu (0,7; 0,2; 0,1; 0) e ocorreu o nível 1: 0,3² + 0,2² + 0,1² = 0,14.
    assert pontuacao_brier(np.array([[0.7, 0.2, 0.1, 0.0]]), [1]) == pytest.approx(0.14)
    assert pontuacao_brier(np.array([[0, 0, 1.0, 0]]), [3]) == pytest.approx(0.0)   # previsão perfeita


def test_log_a_mao_e_piso():
    assert pontuacao_log(np.array([[0.5, 0.5, 0, 0]]), [1]) == pytest.approx(np.log(2))
    # Probabilidade zero para o que ocorreu: o piso de 1e-6 dá -ln(1e-6) ≈ 13,8 (finito).
    assert pontuacao_log(np.array([[1.0, 0, 0, 0]]), [4]) == pytest.approx(-np.log(1e-6))
# [/IA]


# [IA] Claude (Anthropic, Opus 5.5) - 04/12/2026 - Testes da Etapa 8, parte (a), desenvolvidos com o
# auxílio de inteligência artificial, para dar mais agilidade à produção do trabalho: contagem por
# semestre em série construída à mão, G² com conta à mão, concordância com scipy e Proposição 1.
from markov import (  # noqa: E402
    contar_transicoes_sazonais,
    estatistica_G2,
    estatistica_G2_scipy,
)


def test_contagem_sazonal_a_mao():
    # SE 25, 26, 27, 28 consecutivas: 25->26 e 26->27 começam no semestre A; 27->28 no B.
    datas = pd.date_range("2020-06-14", periods=4, freq="7D")
    C_A, C_B = contar_transicoes_sazonais([1, 2, 3, 4], datas, [25, 26, 27, 28])
    assert C_A[0, 1] == 1 and C_A[1, 2] == 1 and C_A.sum() == 2
    assert C_B[2, 3] == 1 and C_B.sum() == 1
    assert np.array_equal(C_A + C_B, contar_transicoes([1, 2, 3, 4], datas))   # A + B = total


def test_G2_zero_quando_grupos_iguais():
    C = np.array([[8, 2, 0, 0], [1, 5, 1, 0], [0, 2, 4, 1], [1, 0, 1, 6]])
    G2, _ = estatistica_G2([C, C])
    assert G2 == pytest.approx(0.0, abs=1e-12)        # mesma dinâmica: nenhuma evidência contra


def test_G2_a_mao():
    # Linha 1: semestre A = (8, 2), semestre B = (2, 8); juntos p = (0,5; 0,5).
    # G² = 2[8 ln(0,8/0,5) + 2 ln(0,2/0,5) + 2 ln(0,2/0,5) + 8 ln(0,8/0,5)] = 2[16 ln 1,6 + 4 ln 0,4]
    C_A = np.zeros((4, 4)); C_A[0, :2] = [8, 2]
    C_B = np.zeros((4, 4)); C_B[0, :2] = [2, 8]
    G2, gl = estatistica_G2([C_A, C_B])
    assert G2 == pytest.approx(2 * (16 * np.log(1.6) + 4 * np.log(0.4)), abs=1e-12)  # ≈ 7,7098
    assert gl == 1                                     # só a linha 1 tem 2 destinos: 2 - 1 = 1


def test_G2_concorda_com_scipy():
    rng = np.random.default_rng(2026)                  # semente exigida pelo enunciado
    C_A = rng.integers(1, 40, size=(4, 4))
    C_B = rng.integers(1, 40, size=(4, 4))
    G2, gl = estatistica_G2([C_A, C_B])
    G2_sp, gl_sp = estatistica_G2_scipy([C_A, C_B])
    assert G2 == pytest.approx(G2_sp, abs=1e-9)
    assert gl == gl_sp == 12                           # 4 linhas × (4 - 1)


def test_produto_de_estocasticas_e_estocastico():
    # Proposição 1: P Q estocástica; aqui P_ref^26 · (P_ref^T normalizada)^26.
    Q = P_REF.T / P_REF.T.sum(axis=1, keepdims=True)
    A = potencia_quadrados_sucessivos(P_REF, 26) @ potencia_quadrados_sucessivos(Q, 26)
    verificar_estocastica(A, tol=1e-10)
# [/IA]


# [IA] Claude (Anthropic, Opus 5.5) - 04/12/2026 - Testes da Etapa 8, parte (b), desenvolvidos com o
# auxílio de inteligência artificial, para dar mais agilidade à produção do trabalho: triplas em série
# construída à mão, estrutura (i, j) -> (j, k), log-verossimilhanças, BIC e marginais.
from markov import (  # noqa: E402
    bic,
    contar_triplas,
    indice_par,
    loglik_ordem1,
    loglik_ordem2,
    marginais_pares,
    matriz_segunda_ordem,
)


def _P16_de_P_ref():
    # Uma cadeia de 1ª ordem vista como 2ª ordem: p_(ij)k = p_jk para qualquer i.
    N = np.zeros((4, 4, 4))
    for i in range(4):
        N[i] = P_REF * 100
    return matriz_segunda_ordem(N, P_REF)[0]


def test_triplas_a_mao_com_lacuna():
    # 1 2 3 | lacuna | 3 3 4: triplas válidas (1,2,3) e (3,3,4). Nenhuma atravessa a lacuna.
    datas = (pd.date_range("2020-01-05", periods=3, freq="7D").tolist()
             + pd.date_range("2020-02-16", periods=3, freq="7D").tolist())
    N = contar_triplas([1, 2, 3, 3, 3, 4], datas)
    assert N.sum() == 2
    assert N[0, 1, 2] == 1 and N[2, 2, 3] == 1


def test_estrutura_16_estados():
    P16 = _P16_de_P_ref()
    verificar_estocastica(P16, tol=1e-12)                       # linhas estocásticas
    for i in range(1, 5):
        for j in range(1, 5):
            linha = P16[indice_par(i, j)]
            permitidos = [indice_par(j, k) for k in range(1, 5)]
            proibidos = [c for c in range(16) if c not in permitidos]
            assert np.all(linha[proibidos] == 0)                # só (i, j) -> (j, k)


def test_par_sem_dados_usa_primeira_ordem():
    N = np.zeros((4, 4, 4)); N[0, 0] = [5, 5, 0, 0]             # só o par (1,1) observado
    P16, sem_dados = matriz_segunda_ordem(N, P_REF)
    assert (1, 1) not in sem_dados and len(sem_dados) == 15
    assert np.allclose(P16[indice_par(2, 3), [indice_par(3, k) for k in range(1, 5)]], P_REF[2])


def test_marginais_de_cadeia_de_1a_ordem_reproduzem_pi():
    # Se a 2ª ordem não acrescenta memória, a marginal de π16 é o π de 4 estados.
    P16 = _P16_de_P_ref()
    ontem, hoje = marginais_pares(pi_sistema_linear(P16))
    assert np.allclose(hoje, PI_REF, atol=1e-6)
    assert np.allclose(ontem, hoje, atol=1e-12)


def test_loglik_a_mao():
    # Origem 1 vinda de 1: destinos (1, 2) com contagens (3, 1); vinda de 2: (1, 3).
    N = np.zeros((4, 4, 4)); N[0, 0, :2] = [3, 1]; N[1, 0, :2] = [1, 3]
    ll1, k1 = loglik_ordem1(N)          # juntando: (4, 4) -> p = (0,5; 0,5)
    ll2, k2 = loglik_ordem2(N)
    assert ll1 == pytest.approx(8 * np.log(0.5)) and k1 == 1
    assert ll2 == pytest.approx(2 * (3 * np.log(0.75) + np.log(0.25))) and k2 == 2
    assert ll2 >= ll1                    # o modelo maior nunca se ajusta pior


def test_bic_formula():
    assert bic(-100.0, 10, 100) == pytest.approx(200 + 10 * np.log(100))
# [/IA]


# [IA] Claude (Anthropic, Opus 5.5) - 05/12/2026 - Testes da Etapa 8, parte (c), desenvolvidos com o
# auxílio de inteligência artificial, para dar mais agilidade à produção do trabalho: leitura da
# população congelada com conferência de hash e métricas por município conferidas com Serra.
import hashlib  # noqa: E402
import json  # noqa: E402

from etapa08 import carregar_populacao, metricas_municipio  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def _ibge_falso(pasta, conteudo: bytes, hash_manifesto: str):
    (pasta / "censo2022_populacao_es.json").write_bytes(conteudo)
    (pasta / "MANIFEST_populacao.txt").write_text(
        "Data e Hora do Download: teste\nfonte,url,num_municipios,sha256\n"
        f"IBGE,url,1,{hash_manifesto}\n", encoding="utf-8")


def test_populacao_le_nome_e_valor(tmp_path):
    dados = json.dumps([{"resultados": [{"series": [
        {"localidade": {"id": "3205002", "nome": "Serra - ES"}, "serie": {"2022": "520653"}}]}]}]).encode()
    _ibge_falso(tmp_path, dados, hashlib.sha256(dados).hexdigest())
    assert carregar_populacao(tmp_path) == {3205002: ("Serra", 520653)}


def test_populacao_recusa_arquivo_alterado(tmp_path):
    # Se o arquivo congelado for editado, o hash não bate com o manifesto e a leitura falha.
    _ibge_falso(tmp_path, b'[{"alterado": true}]', "0" * 64)
    with pytest.raises(AssertionError):
        carregar_populacao(tmp_path)


def test_populacao_congelada_tem_78_municipios():
    pop = carregar_populacao(RAIZ / "data" / "ibge")
    assert len(pop) == 78 and all(v > 0 for _, v in pop.values())


def test_metricas_de_serra_conferem_com_etapas_3_e_5():
    met = metricas_municipio(RAIZ / "data" / "raw" / "3205002.csv")
    assert met["n_transicoes_contadas"] == 573
    assert met["pi_4"] == pytest.approx(0.171030, abs=1e-6)          # e3_pi.csv
    assert met["abs_lambda2"] == pytest.approx(0.879408, abs=1e-6)   # e4_espectro.csv
    assert met["m14_semanas"] == pytest.approx(60.828326, abs=1e-6)  # e5_primeira_passagem.csv
# [/IA]


# [IA] Claude (Anthropic, Opus 5.5) - 05/12/2026 - Testes desenvolvidos com o auxílio de
# inteligência artificial, para dar mais agilidade à produção do trabalho: sorteio das 10 semanas
# da conferência da Etapa 1 (semente 2026) e junção do nível baixado com o anotado do site.
import pandas as pd  # noqa: E402

from conferencia_e1 import juntar_com_site, sortear_semanas  # noqa: E402


def test_sorteio_e_reprodutivel_e_sem_repeticao():
    semanas = list(range(201501, 201553)) + list(range(201601, 201653))
    a = sortear_semanas(semanas)
    assert a == sortear_semanas(semanas)            # mesma semente, mesmo sorteio
    assert len(a) == 10 and len(set(a)) == 10       # 10 semanas distintas
    assert a == sorted(a) and set(a) <= set(semanas)


def test_sorteio_das_semanas_congeladas():
    from etapa05 import carregar_serie_ordenada
    se = carregar_serie_ordenada(RAIZ / "data" / "raw" / "3205002.csv")["SE"]
    assert sortear_semanas(se) == [201515, 201546, 201650, 201848, 201852,
                                   201904, 202007, 202151, 202204, 202413]


def test_juntar_com_site_marca_confere():
    baixada = pd.DataFrame({"geocode": [1, 1, 1], "SE": [10, 11, 12], "nivel_baixado": [2, 3, 4]})
    manual = pd.DataFrame({"geocode": [1, 1, 1], "SE": [10, 11, 12],
                           "nivel_site": [2, 1, None], "observacao": ["", "divergente", ""]})
    t = juntar_com_site(baixada, manual)
    assert t["confere"].iloc[0] == True       # noqa: E712  mesmo nível
    assert t["confere"].iloc[1] == False      # noqa: E712  nível diferente
    assert pd.isna(t["confere"].iloc[2])      # ainda não anotado
# [/IA]


# [IA] Claude (Anthropic, Opus 5.5) - 08/12/2026 - Testes desenvolvidos com o auxílio de inteligência
# artificial, para dar mais agilidade à produção do trabalho: conferência com o boletim da Sesa (Canal 3).
from conferencia_e1 import comparar_com_boletim, totais_anuais  # noqa: E402


def test_totais_anuais_soma_por_ano():
    df = pd.DataFrame({"SE": [202301, 202302, 202401], "casos": [3, 4, 10], "casprov": [2, 4, 9]})
    t = totais_anuais(df)
    assert t["ano"].tolist() == [2023, 2024]
    assert t["casos"].tolist() == [7, 10]
    assert t["casprov"].tolist() == [6, 9]


def test_comparar_com_boletim_razoes():
    totais = pd.DataFrame({"ano": [2023], "casos": [90], "casprov": [80]})
    boletim = pd.DataFrame({"geocode": [1], "municipio": ["X"], "ano": [2023], "semanas": ["SE 01 a 52"],
                            "data_extracao": ["2024-01-02"], "confirmados_laboratorial": [10],
                            "confirmados_clinico_epidemiologico": [70], "descartados": [20],
                            "em_investigacao": [0], "em_branco_ignorado": [0], "total_notificacoes": [100],
                            "boletim": ["b"], "fonte": ["f"]})
    t = comparar_com_boletim(totais, boletim).iloc[0]
    assert t["confirmados_boletim"] == 80
    assert t["notificados_menos_descartados_boletim"] == 80
    assert t["razao_casos_api_sobre_notificacoes"] == 0.9
    assert t["razao_casprov_api_sobre_nao_descartados"] == 1.0
# [/IA]
