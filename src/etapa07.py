# [IA] Claude (Anthropic, Opus 5.5) - 03/12/2026 - Script da Etapa 7, parte 1, desenvolvido com o
# auxílio de inteligência artificial, para dar mais agilidade à produção do trabalho: estimação de
# P com o período de treino (2015-2022), previsões para o período de teste (2023-2025) em h = 1, 4, 8
# e comparação com persistência e climatologia pelas pontuações de Brier e logarítmica.
"""Etapa 7: a matriz prevê bem o que não viu? (validação fora da amostra)"""
import pathlib

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from etapa05 import carregar_serie_ordenada
from markov import (
    contar_transicoes,
    pi_sistema_linear,
    pontuacao_brier,
    pontuacao_log,
    prever_markov,
    verificar_estocastica,
)

ANO_FIM_TREINO = 2022
ANOS_TESTE = (2023, 2025)
HORIZONTES = [1, 4, 8]
METODOS = ["markov", "persistencia", "climatologia"]

CENARIOS = [
    ("serra", "Serra (3205002)", "3205002.csv"),
    ("linhares", "Linhares (3203205)", "3203205.csv"),
]


def estimar_treino(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, int]:
    """Estima P_treino e π_treino usando SOMENTE as semanas de 2015 a 2022.

    O DataFrame é recortado antes da contagem, então nenhuma semana do teste pode entrar
    (verificação obrigatória: nenhuma informação do período de teste na estimação).
    """
    treino = df[df["ano"] <= ANO_FIM_TREINO]
    assert treino["ano"].max() <= ANO_FIM_TREINO, "Semana do teste no treino"
    C = contar_transicoes(treino["nivel"], treino["data_dt"])
    assert np.all(C.sum(axis=1) > 0), "Algum nível não aparece no treino"
    P = C / C.sum(axis=1, keepdims=True)
    verificar_estocastica(P, tol=1e-12)
    return P, pi_sistema_linear(P), int(C.sum())


def montar_previsoes(df: pd.DataFrame, P: np.ndarray, pi: np.ndarray, h: int) -> dict:
    """Para cada semana t do teste com X_{t+h} observado, gera as previsões dos três métodos.

    X_{t+h} é a semana cuja data é exatamente data_t + 7h dias (mesmo calendário semanal).
    """
    nivel_por_data = dict(zip(df["data_dt"], df["nivel"]))
    teste = df[(df["ano"] >= ANOS_TESTE[0]) & (df["ano"] <= ANOS_TESTE[1])]

    datas, atuais, observados = [], [], []
    for data_t, x_t in zip(teste["data_dt"], teste["nivel"]):
        alvo = nivel_por_data.get(data_t + pd.Timedelta(days=7 * h))
        if pd.isna(x_t) or alvo is None or pd.isna(alvo):
            continue
        datas.append(data_t)
        atuais.append(int(x_t))
        observados.append(int(alvo))

    Ph_linhas = {x: prever_markov(P, x, h) for x in range(1, 5)}   # P^h calculada uma vez por estado
    previsoes = {
        "markov": np.array([Ph_linhas[x] for x in atuais]),
        "persistencia": np.eye(4)[np.array(atuais) - 1],              # p = e_{X_t}
        "climatologia": np.tile(pi, (len(atuais), 1)),                # p = π_treino
    }
    # Verificação obrigatória: cada previsão soma 1
    for metodo, prev in previsoes.items():
        assert np.allclose(prev.sum(axis=1), 1.0, atol=1e-10), f"Previsão {metodo} não soma 1"

    return {"datas": datas, "atuais": atuais, "observados": np.array(observados),
            "previsoes": previsoes}


# [IA] Claude (Anthropic, Opus 5.5) - 03/12/2026 - Parte 2 da Etapa 7 desenvolvida com o auxílio de
# inteligência artificial, para dar mais agilidade à produção do trabalho: série de 2024 com a
# probabilidade prevista de nível 4 em h = 4 e o nível observado, em tabela e gráfico.
H_GRAFICO = 4
ANO_GRAFICO = 2024


def serie_prevista_nivel4(df: pd.DataFrame, P: np.ndarray, pi: np.ndarray) -> pd.DataFrame:
    """Para cada semana-alvo de 2024: probabilidade de nível 4 prevista 4 semanas antes e o
    nível que de fato ocorreu.

    A previsão feita na semana t vale para a semana t + 4; o gráfico é desenhado na data-alvo
    (t + 4), para comparar a previsão com o que aconteceu naquela mesma semana.
    """
    r = montar_previsoes(df, P, pi, H_GRAFICO)
    datas_alvo = pd.to_datetime(r["datas"]) + pd.Timedelta(days=7 * H_GRAFICO)
    serie = pd.DataFrame({
        "data_previsao": pd.to_datetime(r["datas"]),
        "data_alvo": datas_alvo,
        "nivel_na_previsao": r["atuais"],
        "prob_nivel4_markov": r["previsoes"]["markov"][:, 3],
        "prob_nivel4_climatologia": r["previsoes"]["climatologia"][:, 3],
        "nivel_observado": r["observados"],
    })
    ano_alvo = df.set_index("data_dt")["ano"]           # ano epidemiológico da semana-alvo
    serie["ano_alvo"] = serie["data_alvo"].map(ano_alvo)
    return serie[serie["ano_alvo"] == ANO_GRAFICO].reset_index(drop=True)


def plotar_2024(serie: pd.DataFrame, nome: str, caminho: pathlib.Path) -> None:
    """Dois painéis com o mesmo eixo de tempo: probabilidade prevista de vermelho (h = 4) e
    nível observado. Semanas observadas em nível 4 aparecem sombreadas nos dois painéis."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 6), sharex=True,
                                   gridspec_kw={"height_ratios": [3, 2]})
    x = serie["data_alvo"]

    # Sombreia as semanas em que o nível observado foi 4 (vermelho)
    for ax in (ax1, ax2):
        for d in x[serie["nivel_observado"] == 4]:
            ax.axvspan(d - pd.Timedelta(days=3.5), d + pd.Timedelta(days=3.5),
                       color="lightgray", alpha=0.6, linewidth=0)

    ax1.plot(x, serie["prob_nivel4_markov"], color="black", marker="o", markersize=3,
             linewidth=1.3, label="Markov: P(nível 4) prevista 4 semanas antes")
    ax1.plot(x, serie["prob_nivel4_climatologia"], color="black", linestyle="--", linewidth=1.0,
             label="Climatologia: π₄ do treino")
    ax1.set_ylim(0, 1)
    ax1.set_ylabel("Probabilidade de nível 4")
    ax1.set_title(f"Previsão de alerta vermelho em {ANO_GRAFICO} (h = {H_GRAFICO}) — {nome}")
    ax1.legend(fontsize=8, loc="upper right")
    ax1.grid(axis="y", linestyle=":", alpha=0.5)

    ax2.step(x, serie["nivel_observado"], where="mid", color="black", linewidth=1.3)
    ax2.set_yticks([1, 2, 3, 4])
    ax2.set_ylim(0.6, 4.4)
    ax2.set_ylabel("Nível observado")
    ax2.set_xlabel("Semana-alvo (área cinza: semanas observadas em nível 4)")
    ax2.grid(axis="y", linestyle=":", alpha=0.5)
    ax2.xaxis.set_major_locator(mdates.MonthLocator())
    meses = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
    ax2.xaxis.set_major_formatter(  # rótulos em português, sem depender do idioma do sistema
        plt.FuncFormatter(lambda v, _: meses[mdates.num2date(v).month - 1]))

    fig.tight_layout()
    fig.savefig(caminho, dpi=300)
    plt.close(fig)
# [/IA]


def executar_etapa7() -> None:
    raiz = pathlib.Path(__file__).resolve().parent.parent
    dir_raw = raiz / "data" / "raw"
    dir_tabelas = raiz / "results" / "tabelas"
    dir_figuras = raiz / "results" / "figuras"
    dir_tabelas.mkdir(parents=True, exist_ok=True)
    dir_figuras.mkdir(parents=True, exist_ok=True)

    linhas = []
    for slug, nome, arquivo in CENARIOS:
        df = carregar_serie_ordenada(dir_raw / arquivo)
        df["ano"] = df["SE"] // 100            # ano epidemiológico (SE no formato AAAASS)

        P, pi, n_trans_treino = estimar_treino(df)
        rotulos = ["nivel_1", "nivel_2", "nivel_3", "nivel_4"]
        pd.DataFrame(P, index=rotulos, columns=rotulos).round(6).to_csv(
            dir_tabelas / f"e7_P_treino_{slug}.csv")

        # Parte 2: série de 2024 (h = 4) em tabela e gráfico
        serie = serie_prevista_nivel4(df, P, pi)
        serie.round({"prob_nivel4_markov": 6, "prob_nivel4_climatologia": 6}).to_csv(dir_tabelas / f"e7_previsao_2024_{slug}.csv", index=False)
        plotar_2024(serie, nome, dir_figuras / f"e7_previsao_2024_{slug}.png")

        for h in HORIZONTES:
            r = montar_previsoes(df, P, pi, h)
            for metodo in METODOS:
                linhas.append({
                    "cenario": nome,
                    "h": h,
                    "metodo": metodo,
                    "n_previsoes": len(r["observados"]),
                    "n_transicoes_treino": n_trans_treino,
                    "brier": round(pontuacao_brier(r["previsoes"][metodo], r["observados"]), 6),
                    "log": round(pontuacao_log(r["previsoes"][metodo], r["observados"]), 6),
                })

    pd.DataFrame(linhas).to_csv(dir_tabelas / "e7_pontuacoes.csv", index=False)


if __name__ == "__main__":
    executar_etapa7()
# [/IA]
