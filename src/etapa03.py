# [IA] Claude (Anthropic, Sonnet 5.5) - 01/12/2026 - Script da Etapa 3 desenvolvido com o auxílio
# de inteligência artificial, para dar mais agilidade à produção do trabalho: aplica os três
# métodos de cálculo de π a Serra, Linhares e ES agregado e salva a tabela de resultados.
"""Etapa 3: distribuição estacionária π por três métodos independentes."""
import pathlib

import numpy as np
import pandas as pd

from markov import (
    autovalores_ordenados,
    limite_wielandt,
    menor_k_positivo,
    pi_autovetor,
    pi_potencias,
    pi_sistema_linear,
    residuo_estacionario,
    verificar_estocastica,
)

# Pontos de partida do método das potências exigidos no enunciado.
INICIOS = {
    "e1": np.array([1.0, 0.0, 0.0, 0.0]),
    "e4": np.array([0.0, 0.0, 0.0, 1.0]),
    "unif": np.array([0.25, 0.25, 0.25, 0.25]),
}


def ler_contagens(caminho: pathlib.Path) -> np.ndarray:
    """Lê a matriz de contagens C (inteiros) salva na Etapa 2."""
    return pd.read_csv(caminho, index_col=0).to_numpy(dtype=float)


def estimar_P(C: np.ndarray) -> np.ndarray:
    """P̂ = C / n_i. Partimos de C (inteiros exatos) e não do CSV de P, que está
    arredondado em 6 casas e não satisfaz P1 = 1 com tolerância 1e-12."""
    return C / C.sum(axis=1, keepdims=True)


def frequencia_empirica(df_aud: pd.DataFrame, geocodes: list[int]) -> np.ndarray:
    """Fração de semanas observadas em cada nível (usa a tabela da Etapa 1)."""
    cols = [f"semanas_nivel_{k}" for k in range(1, 5)]
    contagem = df_aud.loc[df_aud["geocode"].isin(geocodes), cols].sum().to_numpy(dtype=float)
    return contagem / contagem.sum()


def executar_etapa3() -> None:
    raiz = pathlib.Path(__file__).resolve().parent.parent
    dir_tabelas = raiz / "results" / "tabelas"
    df_aud = pd.read_csv(dir_tabelas / "e1_auditoria.csv")

    cenarios = [
        ("serra", "Serra (3205002)", [3205002]),
        ("linhares", "Linhares (3203205)", [3203205]),
        ("es", "Espírito Santo (Agregado)", df_aud["geocode"].tolist()),
    ]

    linhas = []
    for slug, nome, geocodes in cenarios:
        P = estimar_P(ler_contagens(dir_tabelas / f"e2_C_{slug}.csv"))
        verificar_estocastica(P, tol=1e-12)

        # Três métodos independentes
        pi_sis = pi_sistema_linear(P)
        pi_eig = pi_autovetor(P)
        pi_pot = {}
        iteracoes = {}
        for nome_ini, pi0 in INICIOS.items():
            pi_pot[nome_ini], iteracoes[nome_ini] = pi_potencias(P, pi0)

        # Discrepância máxima entre métodos (verificação obrigatória: < 1e-10)
        todos = [pi_sis, pi_eig, *pi_pot.values()]
        discrepancia = max(float(np.max(np.abs(p - pi_sis))) for p in todos)
        assert discrepancia < 1e-10, f"Métodos discordam em {nome}: {discrepancia:.2e}"

        k = menor_k_positivo(P)
        lambda2 = float(np.abs(autovalores_ordenados(P)[1]))
        freq = frequencia_empirica(df_aud, geocodes)

        linha = {"cenario": nome}
        linha.update({f"pi_{j + 1}": round(float(pi_sis[j]), 6) for j in range(4)})
        linha.update({
            "iter_e1": iteracoes["e1"],
            "iter_e4": iteracoes["e4"],
            "iter_unif": iteracoes["unif"],
            "discrepancia_max": discrepancia,
            "residuo_l1": residuo_estacionario(P, pi_sis),
            "menor_k_positivo": k,
            "limite_wielandt": limite_wielandt(4),
            "abs_lambda2": round(lambda2, 6),
        })
        linha.update({f"freq_{j + 1}": round(float(freq[j]), 6) for j in range(4)})
        linha["dif_l1_pi_freq"] = round(float(np.abs(pi_sis - freq).sum()), 6)
        linhas.append(linha)

    pd.DataFrame(linhas).to_csv(dir_tabelas / "e3_pi.csv", index=False)


if __name__ == "__main__":
    executar_etapa3()
# [/IA]
