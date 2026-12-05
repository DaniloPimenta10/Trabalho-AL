# [IA] Claude (Anthropic, Sonnet 5.5) - 30/11/2026 - Módulo desenvolvido com o auxílio de
# inteligência artificial, para dar mais agilidade à produção do trabalho: distribuição
# estacionária por sistema linear (Etapa 3, método i), por método das potências (método ii),
# por autovetor à esquerda (método iii), primitividade, resíduo e checagem de matriz estocástica.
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


def pi_autovetor(P: np.ndarray) -> np.ndarray:
    """Distribuição estacionária como autovetor à ESQUERDA de λ = 1.

    π P = π  <=>  Pᵀ πᵀ = πᵀ, ou seja, πᵀ é autovetor de Pᵀ associado a λ = 1.
    numpy.linalg.eig usa o algoritmo QR (sobre a forma de Hessenberg).
    O autovetor devolvido tem escala e sinal arbitrários, por isso dividimos
    pela soma das componentes: isso normaliza (Σπ = 1) e corrige o sinal.
    """
    P = np.asarray(P, dtype=float)
    autovalores, autovetores = np.linalg.eig(P.T)

    i = int(np.argmin(np.abs(autovalores - 1.0)))  # autovalor mais próximo de 1
    v = autovetores[:, i]
    if np.max(np.abs(v.imag)) > 1e-10:
        raise ValueError("Autovetor de λ = 1 com parte imaginária relevante.")
    v = v.real

    return v / v.sum()


def menor_k_positivo(P: np.ndarray, k_max: int = 100) -> int | None:
    """Menor k com P^k > 0 (todas as entradas estritamente positivas).

    Se existe, P é primitiva (Perron-Frobenius). Devolve None se não houver
    k <= k_max, o que indica que P não é primitiva.
    """
    P = np.asarray(P, dtype=float)
    Pk = P.copy()
    for k in range(1, k_max + 1):
        if np.all(Pk > 0):
            return k
        Pk = Pk @ P   # P^(k+1)
    return None


def limite_wielandt(n: int) -> int:
    """Limite de Wielandt: toda matriz primitiva n×n tem P^k > 0 para k = (n-1)^2 + 1."""
    return (n - 1) ** 2 + 1


def autovalores_ordenados(P: np.ndarray) -> np.ndarray:
    """Autovalores de P ordenados por módulo decrescente (o primeiro é λ1 = 1)."""
    w = np.linalg.eigvals(np.asarray(P, dtype=float))
    return w[np.argsort(-np.abs(w))]
# [/IA]


# [IA] Claude (Anthropic, Sonnet 5.5) - 01/12/2026 - Funções da Etapa 4 (meia-vida, potências por
# quadrados sucessivos, potências por diagonalização e condicionamento) desenvolvidas com o
# auxílio de inteligência artificial, para dar mais agilidade à produção do trabalho.
def meia_vida(abs_lambda2: float) -> float:
    """Meia-vida n_1/2 = ln(1/2) / ln|λ2|, em semanas.

    O erro de ||π(0)P^n - π|| cai como |λ2|^n; a meia-vida é o n em que ele cai pela metade.
    """
    return float(np.log(0.5) / np.log(abs_lambda2))


def potencia_quadrados_sucessivos(P: np.ndarray, n: int) -> np.ndarray:
    """P^n por quadrados sucessivos (exponenciação binária), com laço explícito.

    Escrevemos n em binário. Exemplo: 52 = 32 + 16 + 4, logo P^52 = P^32 · P^16 · P^4.
    Elevamos a base ao quadrado a cada passo (P, P^2, P^4, P^8, ...) e multiplicamos
    no resultado quando o bit correspondente de n vale 1. Usa ~log2(n) quadrados,
    em vez de n-1 multiplicações.
    """
    base = np.asarray(P, dtype=float).copy()
    resultado = np.eye(base.shape[0])
    while n > 0:
        if n % 2 == 1:          # bit atual de n é 1: incorpora a base ao resultado
            resultado = resultado @ base
        base = base @ base      # P^(2^j) -> P^(2^(j+1))
        n //= 2
    return resultado


def potencia_diagonalizacao(P: np.ndarray, n: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """P^n por diagonalização: P = V Λ V^-1  =>  P^n = V Λ^n V^-1.

    Só os autovalores são elevados a n. Retorna (P^n, autovalores, V).
    Se P não for diagonalizável ou V for mal condicionada, o resultado perde precisão.
    """
    P = np.asarray(P, dtype=float)
    w, V = np.linalg.eig(P)
    Pn = V @ np.diag(w ** n) @ np.linalg.inv(V)
    if np.max(np.abs(Pn.imag)) > 1e-10:
        raise ValueError("P^n com parte imaginária relevante.")
    return Pn.real, w, V


def condicao_1(V: np.ndarray) -> float:
    """Número de condição κ1(V) = ||V||_1 · ||V^-1||_1 (norma 1 de matriz = maior soma de coluna)."""
    return float(np.linalg.norm(V, 1) * np.linalg.norm(np.linalg.inv(V), 1))


def erro_convergencia(P: np.ndarray, pi: np.ndarray, n_max: int) -> np.ndarray:
    """Matriz (n_max+1) × n: linha n, coluna i = ||e_i P^n - π||_1, para n = 0..n_max."""
    P = np.asarray(P, dtype=float)
    d = P.shape[0]
    erros = np.zeros((n_max + 1, d))
    Pn = np.eye(d)                       # P^0
    for n in range(n_max + 1):
        erros[n, :] = np.abs(Pn - pi).sum(axis=1)   # linha i de P^n é e_i P^n
        Pn = Pn @ P
    return erros
# [/IA]

# [IA] Gemini - 02/12/2026 - Funções matemáticas da Etapa 5 (permanência média, matriz de
# primeira passagem via sistemas 3x3 e via matriz fundamental Z, e fórmula de Kac).
def permanencia_media_teorica(P: np.ndarray) -> np.ndarray:
    """Tempo médio esperado de permanência em cada estado: E[D_i] = 1 / (1 - p_ii)."""
    P = np.asarray(P, dtype=float)
    return 1.0 / (1.0 - np.diag(P))


def matriz_primeira_passagem_sistemas(P: np.ndarray) -> np.ndarray:
    """Calcula a matriz M = (m_ij) resolvendo quatro sistemas lineares 3x3.

    Para cada destino j fixo:
      - O vetor m_{(-j), j} (com i != j) resolve (I_3 - P_{(-j)}) m = 1_3.
      - O tempo médio de retorno m_jj é obtido por m_jj = 1 + sum_{k != j} p_jk * m_kj.
    """
    P = np.asarray(P, dtype=float)
    n = P.shape[0]
    M = np.zeros((n, n), dtype=float)

    for j in range(n):
        idx_outros = [i for i in range(n) if i != j]
        P_sub = P[np.ix_(idx_outros, idx_outros)]
        A = np.eye(n - 1) - P_sub
        b = np.ones(n - 1)
        m_outros = np.linalg.solve(A, b)

        for pos, i in enumerate(idx_outros):
            M[i, j] = m_outros[pos]

        # Tempo médio de retorno m_jj pelo passo inicial a partir de j
        M[j, j] = 1.0 + float(np.dot(P[j, idx_outros], m_outros))

    return M


def matriz_fundamental(P: np.ndarray, pi: np.ndarray | None = None) -> np.ndarray:
    """Matriz fundamental de Kemeny & Snell: Z = (I - P + 1·π)^(-1)."""
    P = np.asarray(P, dtype=float)
    n = P.shape[0]
    if pi is None:
        pi = pi_sistema_linear(P)
    pi = np.asarray(pi, dtype=float).reshape(1, n)
    um_pi = np.ones((n, 1)) @ pi
    return np.linalg.inv(np.eye(n) - P + um_pi)


def matriz_primeira_passagem_fundamental(P: np.ndarray, pi: np.ndarray | None = None) -> np.ndarray:
    """Calcula M = (m_ij) via matriz fundamental Z:
    m_ij = (z_jj - z_ij) / π_j para i != j, e m_jj = 1 / π_j.
    """
    P = np.asarray(P, dtype=float)
    n = P.shape[0]
    if pi is None:
        pi = pi_sistema_linear(P)
    Z = matriz_fundamental(P, pi)
    M = np.zeros((n, n), dtype=float)

    for j in range(n):
        for i in range(n):
            if i == j:
                M[j, j] = 1.0 / pi[j]
            else:
                M[i, j] = (Z[j, j] - Z[i, j]) / pi[j]

    return M
# [/IA]


# [IA] Claude (Anthropic, Opus 5.5) - 03/12/2026 - Funções da Etapa 6, partes (a) e (b) (cadeia
# absorvente: decomposição em Q e R, matriz fundamental N, tempo e variância até a absorção e
# probabilidades de absorção B), desenvolvidas com o auxílio de inteligência artificial, para dar
# mais agilidade à produção do trabalho.
def decompor_absorvente(P: np.ndarray, transientes: list[int],
                        absorventes: list[int]) -> tuple[np.ndarray, np.ndarray]:
    """Separa P nos blocos Q (transiente -> transiente) e R (transiente -> absorvente).

    Os índices começam em 0 (nível 1 = índice 0). Tornar um estado absorvente equivale a
    trocar sua linha por e_j (p_jj = 1); como só usamos as linhas dos transientes, basta
    recortar os blocos:
        P (reordenada) = | Q  R |
                         | 0  I |
    """
    P = np.asarray(P, dtype=float)
    Q = P[np.ix_(transientes, transientes)]
    R = P[np.ix_(transientes, absorventes)]
    return Q, R


def matriz_fundamental_absorvente(Q: np.ndarray) -> np.ndarray:
    """N = (I - Q)^-1. N[i, j] = número esperado de visitas ao transiente j saindo de i
    antes da absorção. É invertível quando a absorção é certa (Q^k -> 0)."""
    Q = np.asarray(Q, dtype=float)
    return np.linalg.inv(np.eye(Q.shape[0]) - Q)


def tempo_absorcao(N: np.ndarray) -> np.ndarray:
    """t = N·1: tempo médio (em semanas) até a absorção, a partir de cada transiente."""
    return N @ np.ones(N.shape[0])


def tempo_absorcao_sistema(Q: np.ndarray) -> np.ndarray:
    """Caminho independente para t: resolve (I - Q) t = 1 por LU, sem inverter a matriz."""
    Q = np.asarray(Q, dtype=float)
    return np.linalg.solve(np.eye(Q.shape[0]) - Q, np.ones(Q.shape[0]))


def variancia_absorcao(N: np.ndarray, t: np.ndarray) -> np.ndarray:
    """Variância do tempo até a absorção: (2N - I)t - t∘t (t∘t = quadrado componente a componente)."""
    return (2.0 * N - np.eye(N.shape[0])) @ t - t * t


def prob_absorcao(N: np.ndarray, R: np.ndarray) -> np.ndarray:
    """B = N·R. B[i, k] = probabilidade de ser absorvido no absorvente k saindo do transiente i."""
    return N @ R


def prob_absorcao_sistema(Q: np.ndarray, R: np.ndarray) -> np.ndarray:
    """Caminho independente para B: resolve (I - Q) B = R por LU (uma coluna de R por vez)."""
    Q = np.asarray(Q, dtype=float)
    return np.linalg.solve(np.eye(Q.shape[0]) - Q, np.asarray(R, dtype=float))
# [/IA]


# [IA] Claude (Anthropic, Opus 5.5) - 03/12/2026 - Funções da Etapa 6, partes (c) e (d) (intervalo de
# confiança binomial de Wilson e série de Neumann), desenvolvidas com o auxílio de inteligência
# artificial, para dar mais agilidade à produção do trabalho.
def intervalo_wilson(sucessos: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    """Intervalo de confiança de 95% de Wilson para uma proporção binomial.

    Com p̂ = sucessos/n:
        centro = (p̂ + z²/2n) / (1 + z²/n)
        meia_largura = z·sqrt(p̂(1-p̂)/n + z²/4n²) / (1 + z²/n)
    Preferimos Wilson ao intervalo de Wald (p̂ ± z·sqrt(p̂(1-p̂)/n)) porque ele continua
    dentro de [0, 1] e se comporta bem com n pequeno ou p̂ perto de 0 ou 1.
    """
    if n == 0:
        return float("nan"), float("nan")
    p = sucessos / n
    den = 1.0 + z * z / n
    centro = (p + z * z / (2 * n)) / den
    meia = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return float(centro - meia), float(centro + meia)


def erros_serie_neumann(Q: np.ndarray, K_lista: list[int]) -> dict[int, float]:
    """Erro ||S_K - N||_1 da soma parcial S_K = I + Q + ... + Q^K, para cada K em K_lista.

    A soma é acumulada num laço explícito (Q^k = Q^(k-1)·Q). Pela Proposição 4, se
    ||Q^m||_inf < 1 para algum m, a série converge para N = (I - Q)^-1.
    """
    Q = np.asarray(Q, dtype=float)
    n = Q.shape[0]
    N = np.linalg.inv(np.eye(n) - Q)
    alvo = set(K_lista)
    erros: dict[int, float] = {}

    Qk = np.eye(n)        # Q^0
    S = np.eye(n)         # S_0 = I
    for k in range(0, max(K_lista) + 1):
        if k > 0:
            Qk = Qk @ Q   # Q^k
            S = S + Qk    # S_k = S_(k-1) + Q^k
        if k in alvo:
            erros[k] = float(np.linalg.norm(S - N, 1))
    return erros


def menor_m_norma_inf_menor_que_1(Q: np.ndarray, m_max: int = 1000) -> int | None:
    """Menor m com ||Q^m||_inf < 1 (maior soma de linha), hipótese da Proposição 4."""
    Q = np.asarray(Q, dtype=float)
    Qm = Q.copy()
    for m in range(1, m_max + 1):
        if np.linalg.norm(Qm, np.inf) < 1.0:
            return m
        Qm = Qm @ Q
    return None
# [/IA]


# [IA] Claude (Anthropic, Opus 5.5) - 03/12/2026 - Funções da Etapa 7, parte 1 (contagem de transições
# com filtro de período, previsão por potência de matriz e pontuações de Brier e logarítmica),
# desenvolvidas com o auxílio de inteligência artificial, para dar mais agilidade à produção do trabalho.
def contar_transicoes(niveis, datas, ano_max: int | None = None, anos=None) -> np.ndarray:
    """Matriz de contagens C (4×4) de transições válidas X_t -> X_{t+1}.

    Uma transição é válida quando as duas semanas são consecutivas (7 dias) e ambas têm
    nível registrado: nenhuma transição atravessa uma lacuna.
    Se ano_max for dado (com `anos` = ano epidemiológico de cada semana), só entram
    transições cujas DUAS semanas têm ano <= ano_max (usado para o período de treino).
    """
    niveis = np.asarray(niveis, dtype=float)
    datas = np.asarray(datas, dtype="datetime64[D]")
    C = np.zeros((4, 4), dtype=int)
    for t in range(len(niveis) - 1):
        if np.isnan(niveis[t]) or np.isnan(niveis[t + 1]):
            continue
        if datas[t + 1] - datas[t] != np.timedelta64(7, "D"):
            continue                                  # lacuna: não conta
        if ano_max is not None and (anos[t] > ano_max or anos[t + 1] > ano_max):
            continue                                  # fora do período de treino
        C[int(niveis[t]) - 1, int(niveis[t + 1]) - 1] += 1
    return C


def prever_markov(P: np.ndarray, estado_atual: int, h: int) -> np.ndarray:
    """Previsão a h semanas: p = e_{X_t} P^h (linha X_t de P^h). estado_atual de 1 a 4."""
    return potencia_quadrados_sucessivos(P, h)[estado_atual - 1]


def pontuacao_brier(previsoes: np.ndarray, observados) -> float:
    """Brier multicategoria: BS = (1/T) Σ_t ||p_t - e_{X_{t+h}}||_2^2. Menor é melhor."""
    previsoes = np.asarray(previsoes, dtype=float)
    reais = np.zeros_like(previsoes)
    reais[np.arange(len(previsoes)), np.asarray(observados, dtype=int) - 1] = 1.0
    return float(np.mean(np.sum((previsoes - reais) ** 2, axis=1)))


def pontuacao_log(previsoes: np.ndarray, observados, piso: float = 1e-6) -> float:
    """Pontuação logarítmica: -(1/T) Σ_t ln p_t(X_{t+h}), com piso de 1e-6 para evitar ln(0)."""
    previsoes = np.asarray(previsoes, dtype=float)
    p_obs = previsoes[np.arange(len(previsoes)), np.asarray(observados, dtype=int) - 1]
    return float(-np.mean(np.log(np.maximum(p_obs, piso))))
# [/IA]


# [IA] Claude (Anthropic, Opus 5.5) - 04/12/2026 - Funções da Etapa 8, parte (a) (contagem de transições
# por semestre epidemiológico e teste de homogeneidade G² por duas implementações), desenvolvidas com
# o auxílio de inteligência artificial, para dar mais agilidade à produção do trabalho.
def contar_transicoes_sazonais(niveis, datas, semanas_ep, corte: int = 26) -> tuple[np.ndarray, np.ndarray]:
    """Separa as transições válidas pela semana epidemiológica em que COMEÇAM.

    Grupo A: transições que começam nas SE 1..corte (1º semestre).
    Grupo B: transições que começam nas SE corte+1 em diante (2º semestre).
    Como cada transição válida cai em exatamente um grupo, C_A + C_B = C (matriz total).
    """
    niveis = np.asarray(niveis, dtype=float)
    datas = np.asarray(datas, dtype="datetime64[D]")
    semanas_ep = np.asarray(semanas_ep, dtype=int)
    C_A = np.zeros((4, 4), dtype=int)
    C_B = np.zeros((4, 4), dtype=int)
    for t in range(len(niveis) - 1):
        if np.isnan(niveis[t]) or np.isnan(niveis[t + 1]):
            continue
        if datas[t + 1] - datas[t] != np.timedelta64(7, "D"):
            continue                                   # lacuna: não conta
        alvo = C_A if semanas_ep[t] <= corte else C_B
        alvo[int(niveis[t]) - 1, int(niveis[t + 1]) - 1] += 1
    return C_A, C_B


def estatistica_G2(contagens_por_grupo: list[np.ndarray]) -> tuple[float, int]:
    """Teste de razão de verossimilhança para homogeneidade entre grupos (ex.: semestres A e B).

    G² = 2 Σ_s Σ_ij n_ij^(s) ln( p̂_ij^(s) / p̂_ij ),
    em que p̂^(s) é a matriz estimada só com o grupo s e p̂ é a matriz com todos os grupos juntos.
    Termos com n_ij^(s) = 0 valem 0 (limite de x ln x quando x -> 0).

    Graus de liberdade: gl = (S - 1) Σ_i (c_i - 1), em que c_i é o número de entradas positivas
    da linha i da matriz agregada (com S = 2 grupos, gl = Σ_i (c_i - 1)). Linhas sem nenhuma
    transição não têm parâmetros e ficam de fora.
    """
    grupos = [np.asarray(C, dtype=float) for C in contagens_por_grupo]
    total = sum(grupos)
    p_total = np.divide(total, total.sum(axis=1, keepdims=True),
                        out=np.zeros_like(total), where=total.sum(axis=1, keepdims=True) > 0)

    G2 = 0.0
    for C in grupos:
        p_grupo = np.divide(C, C.sum(axis=1, keepdims=True),
                            out=np.zeros_like(C), where=C.sum(axis=1, keepdims=True) > 0)
        mascara = C > 0
        G2 += float(np.sum(C[mascara] * np.log(p_grupo[mascara] / p_total[mascara])))
    G2 *= 2.0

    c = (total > 0).sum(axis=1)
    gl = int((len(grupos) - 1) * np.sum(c[c > 0] - 1))
    return G2, gl


def estatistica_G2_scipy(contagens_por_grupo: list[np.ndarray]) -> tuple[float, int]:
    """Segunda implementação de G², independente: para cada estado de origem i, monta a tabela de
    contingência (grupo × destino) e usa scipy.stats.chi2_contingency com
    lambda_="log-likelihood" (estatística G de Wilks). Somando as linhas, obtém-se G² e gl."""
    from scipy.stats import chi2_contingency

    grupos = [np.asarray(C, dtype=float) for C in contagens_por_grupo]
    total = sum(grupos)
    G2, gl = 0.0, 0
    for i in range(total.shape[0]):
        colunas = total[i] > 0
        if colunas.sum() < 2:
            continue                          # 0 ou 1 destino possível: nada a testar nesta linha
        tabela = np.array([C[i, colunas] for C in grupos])
        tabela = tabela[tabela.sum(axis=1) > 0]   # grupo sem nenhuma saída de i não entra
        if tabela.shape[0] < 2:
            continue
        estat, _, graus, _ = chi2_contingency(tabela, correction=False, lambda_="log-likelihood")
        G2 += float(estat)
        gl += int(graus)
    return G2, gl
# [/IA]


# [IA] Claude (Anthropic, Opus 5.5) - 04/12/2026 - Funções da Etapa 8, parte (b) (cadeia de 2ª ordem
# como cadeia de 1ª ordem em 16 estados, log-verossimilhanças das ordens 1 e 2, BIC e marginais),
# desenvolvidas com o auxílio de inteligência artificial, para dar mais agilidade à produção do trabalho.
def indice_par(i: int, j: int) -> int:
    """Índice do estado ampliado (X_{t-1}, X_t) = (i, j), com níveis de 1 a 4: 0..15."""
    return 4 * (i - 1) + (j - 1)


def contar_triplas(niveis, datas) -> np.ndarray:
    """N[i, j, k] = número de triplas (X_{t-1}, X_t, X_{t+1}) = (i+1, j+1, k+1) em três semanas
    consecutivas com nível registrado. Nenhuma tripla atravessa lacuna."""
    niveis = np.asarray(niveis, dtype=float)
    datas = np.asarray(datas, dtype="datetime64[D]")
    semana = np.timedelta64(7, "D")
    N = np.zeros((4, 4, 4), dtype=int)
    for t in range(1, len(niveis) - 1):
        trio = niveis[t - 1:t + 2]
        if np.any(np.isnan(trio)):
            continue
        if datas[t] - datas[t - 1] != semana or datas[t + 1] - datas[t] != semana:
            continue
        N[int(trio[0]) - 1, int(trio[1]) - 1, int(trio[2]) - 1] += 1
    return N


def matriz_segunda_ordem(N: np.ndarray, P1: np.ndarray) -> tuple[np.ndarray, list[tuple[int, int]]]:
    """Matriz 16×16 da cadeia de 2ª ordem escrita como cadeia de 1ª ordem nos pares (i, j).

    Do estado (i, j) só se vai a (j, k), com probabilidade p̂_(ij)k = n_ijk / n_ij· (máxima
    verossimilhança). As demais entradas da linha são zero (estrutura (i, j) -> (j, k)).
    Um par (i, j) sem nenhuma tripla observada não tem estimativa; nesse caso usamos a linha j da
    cadeia de 1ª ordem (P1) para manter a matriz estocástica, e o par é devolvido na lista.
    """
    P16 = np.zeros((16, 16))
    sem_dados = []
    for i in range(1, 5):
        for j in range(1, 5):
            linha = N[i - 1, j - 1].astype(float)
            probs = linha / linha.sum() if linha.sum() > 0 else np.asarray(P1, dtype=float)[j - 1]
            if linha.sum() == 0:
                sem_dados.append((i, j))
            for k in range(1, 5):
                P16[indice_par(i, j), indice_par(j, k)] = probs[k - 1]
    return P16, sem_dados


def loglik_ordem1(N: np.ndarray) -> tuple[float, int]:
    """Log-verossimilhança da 1ª ordem nas MESMAS transições j -> k usadas pela 2ª ordem.

    p̂_jk = Σ_i n_ijk / Σ_i Σ_k n_ijk  e  ℓ1 = Σ n_jk ln p̂_jk.
    Parâmetros livres: Σ_j (c_j - 1), com c_j = número de destinos observados a partir de j.
    """
    n_jk = N.sum(axis=0).astype(float)
    ll, k = 0.0, 0
    for j in range(4):
        tot = n_jk[j].sum()
        if tot == 0:
            continue
        pos = n_jk[j] > 0
        ll += float(np.sum(n_jk[j, pos] * np.log(n_jk[j, pos] / tot)))
        k += int(pos.sum()) - 1
    return ll, k


def loglik_ordem2(N: np.ndarray) -> tuple[float, int]:
    """Log-verossimilhança da 2ª ordem: ℓ2 = Σ n_ijk ln(n_ijk / n_ij·).
    Parâmetros livres: Σ_(i,j) (c_ij - 1), contando só os pares (i, j) observados."""
    ll, k = 0.0, 0
    for i in range(4):
        for j in range(4):
            linha = N[i, j].astype(float)
            tot = linha.sum()
            if tot == 0:
                continue
            pos = linha > 0
            ll += float(np.sum(linha[pos] * np.log(linha[pos] / tot)))
            k += int(pos.sum()) - 1
    return ll, k


def bic(loglik: float, n_parametros: int, n_obs: int) -> float:
    """BIC = -2ℓ + k ln n. Menor é melhor: premia o ajuste e penaliza o número de parâmetros."""
    return float(-2.0 * loglik + n_parametros * np.log(n_obs))


def marginais_pares(pi16: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Marginais da distribuição nos pares (X_{t-1}, X_t): (de X_{t-1}, de X_t)."""
    M = np.asarray(pi16, dtype=float).reshape(4, 4)   # M[i, j] = π(i, j)
    return M.sum(axis=1), M.sum(axis=0)
# [/IA]
