# [IA] Claude (Anthropic, Sonnet 5.5) - 01/12/2026 - Script da Etapa 4 desenvolvido com o auxílio
# de inteligência artificial, para dar mais agilidade à produção do trabalho: espectro, meia-vida,
# P^52 por dois caminhos, condicionamento de V e gráficos de convergência.
"""Etapa 4: por quanto tempo o presente informa o futuro (espectro e convergência)."""
import pathlib

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from etapa03 import estimar_P, ler_contagens
from markov import (
    autovalores_ordenados,
    condicao_1,
    erro_convergencia,
    meia_vida,
    pi_sistema_linear,
    potencia_diagonalizacao,
    potencia_quadrados_sucessivos,
)

N_ANO = 52          # potência pedida no enunciado (um ano de semanas)
N_MAX_GRAFICO = 150  # horizonte do gráfico de convergência

# Estilos distintos por tipo de linha e marcador (não por cor), como exige o enunciado.
ESTILOS = [("-", "o"), ("--", "s"), ("-.", "^"), (":", "D")]


def plotar_convergencia(erros: np.ndarray, abs_lambda2: float, titulo: str,
                        caminho: pathlib.Path) -> None:
    """Gráfico de ||e_i P^n - π||_1 em escala log, com a reta de referência C|λ2|^n."""
    n = np.arange(erros.shape[0])
    piso = 1e-16                              # evita log(0) quando o erro zera
    erros = np.maximum(erros, piso)

    # C é escolhido como a menor constante que faz C|λ2|^n majorar todas as curvas (n >= 1).
    C = float(np.max(erros[1:] / abs_lambda2 ** n[1:, None]))

    fig, ax = plt.subplots(figsize=(7, 5))
    for i, (ls, marcador) in enumerate(ESTILOS):
        ax.semilogy(n, erros[:, i], linestyle=ls, marker=marcador, markevery=10,
                    color="black", linewidth=1.0, markersize=5,
                    label=f"início no nível {i + 1}")
    ax.semilogy(n, C * abs_lambda2 ** n, color="gray", linewidth=2.0, alpha=0.7,
                label=f"referência C|λ₂|ⁿ (|λ₂| = {abs_lambda2:.4f})")

    ax.set_ylim(bottom=1e-10)
    ax.set_xlabel("n (semanas)")
    ax.set_ylabel(r"$\|e_i P^n - \pi\|_1$")
    ax.set_title(titulo)
    ax.grid(True, which="both", linestyle=":", alpha=0.4)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(caminho, dpi=300)
    plt.close(fig)


def executar_etapa4() -> None:
    raiz = pathlib.Path(__file__).resolve().parent.parent
    dir_tabelas = raiz / "results" / "tabelas"
    dir_figuras = raiz / "results" / "figuras"
    dir_figuras.mkdir(parents=True, exist_ok=True)

    cenarios = [
        ("serra", "Serra (3205002)"),
        ("linhares", "Linhares (3203205)"),
        ("es", "Espírito Santo (Agregado)"),
    ]

    linhas = []
    for slug, nome in cenarios:
        P = estimar_P(ler_contagens(dir_tabelas / f"e2_C_{slug}.csv"))
        pi = pi_sistema_linear(P)

        # Espectro ordenado por módulo, |λ2| e meia-vida
        w = autovalores_ordenados(P)
        abs_l2 = float(np.abs(w[1]))
        n_meia = meia_vida(abs_l2)

        # Verificação obrigatória: soma = traço e produto = determinante (tol. 1e-10)
        erro_traco = abs(w.sum() - np.trace(P))
        erro_det = abs(np.prod(w) - np.linalg.det(P))
        assert erro_traco < 1e-10, f"Traço difere da soma dos autovalores em {nome}"
        assert erro_det < 1e-10, f"Determinante difere do produto dos autovalores em {nome}"

        # P^52 por dois caminhos independentes
        P52_quad = potencia_quadrados_sucessivos(P, N_ANO)
        P52_diag, _, V = potencia_diagonalizacao(P, N_ANO)
        dif_L1 = float(np.linalg.norm(P52_quad - P52_diag, 1))
        kappa = condicao_1(V)

        linha = {"cenario": nome}
        for k in range(4):
            if abs(w[k].imag) < 1e-12:
                linha[f"lambda_{k + 1}"] = f"{w[k].real:.6f}"
            else:
                linha[f"lambda_{k + 1}"] = f"{w[k].real:.6f}{w[k].imag:+.6f}j"
        linha.update({
            "abs_lambda2": round(abs_l2, 6),
            "meia_vida_semanas": round(n_meia, 6),
            "autovalores_complexos": bool(np.any(np.abs(w.imag) > 1e-12)),
            "erro_traco": float(erro_traco),
            "erro_determinante": float(erro_det),
            "dif_L1_P52_quad_vs_diag": dif_L1,
            "kappa1_V": round(kappa, 6),
        })
        linhas.append(linha)

        # Gráfico de convergência (n = 0..150)
        erros = erro_convergencia(P, pi, N_MAX_GRAFICO)
        plotar_convergencia(erros, abs_l2, f"Convergência a π — {nome}",
                            dir_figuras / f"e4_convergencia_{slug}.png")

    pd.DataFrame(linhas).to_csv(dir_tabelas / "e4_espectro.csv", index=False)


if __name__ == "__main__":
    executar_etapa4()
# [/IA]
