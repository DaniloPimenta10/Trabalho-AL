# [IA] Claude (Anthropic, Opus 5.5) - 05/12/2026 - Script desenvolvido com o auxílio de inteligência
# artificial, para dar mais agilidade à produção do trabalho: sorteio (semente 2026) das 10 semanas da
# conferência da Etapa 1 contra o relatório do InfoDengue (Canal 2) e montagem da tabela de conferência.
"""Etapa 1 — conferência de 10 semanas sorteadas contra o site do InfoDengue (Canal 2).

Fluxo:
  1. As 10 semanas são sorteadas com numpy.random.default_rng(2026) entre as semanas epidemiológicas
     presentes nos dados congelados. As MESMAS semanas são usadas para Serra e para Linhares.
  2. Na primeira execução é criada a planilha data/conferencia/niveis_site.csv, com a coluna
     `nivel_site` em branco. Ela é preenchida À MÃO com o nível mostrado em
     https://info.dengue.mat.br/alerta/<geocode>/dengue para cada semana (e, se houver divergência,
     uma observação). Por ser um registro manual, fica em data/ e não é sobrescrita.
  3. A cada execução, results/tabelas/e1_conferencia_infodengue.csv junta o nível baixado (API,
     cópia congelada) com o nível anotado do site e marca se conferem.
"""
import pathlib

import numpy as np
import pandas as pd

from etapa05 import carregar_serie_ordenada

SEMENTE = 2026
N_SEMANAS = 10
MUNICIPIOS = [(3205002, "Serra"), (3203205, "Linhares")]
COLUNAS_MANUAIS = ["geocode", "municipio", "SE", "data_iniSE", "nivel_site", "observacao"]


def sortear_semanas(semanas_disponiveis, n: int = N_SEMANAS, semente: int = SEMENTE) -> list[int]:
    """Sorteia n semanas epidemiológicas distintas (sem reposição), em ordem crescente."""
    rng = np.random.default_rng(semente)
    semanas = np.sort(np.unique(np.asarray(semanas_disponiveis, dtype=int)))
    return sorted(int(s) for s in rng.choice(semanas, size=n, replace=False))


def tabela_baixada(dir_raw: pathlib.Path, semanas: list[int]) -> pd.DataFrame:
    """Nível e versão do modelo das semanas sorteadas, lidos dos CSV congelados."""
    linhas = []
    for geocode, nome in MUNICIPIOS:
        df = carregar_serie_ordenada(dir_raw / f"{geocode}.csv").set_index("SE")
        for se in semanas:
            r = df.loc[se]
            linhas.append({"geocode": geocode, "municipio": nome, "SE": se,
                           "data_iniSE": r["data_iniSE"], "nivel_baixado": int(r["nivel"]),
                           "versao_modelo": r["versao_modelo"]})
    return pd.DataFrame(linhas)


def juntar_com_site(baixada: pd.DataFrame, manual: pd.DataFrame) -> pd.DataFrame:
    """Junta o nível baixado com o anotado do site; `confere` fica vazio enquanto não houver anotação."""
    t = baixada.merge(manual[["geocode", "SE", "nivel_site", "observacao"]], on=["geocode", "SE"], how="left")
    preenchido = t["nivel_site"].notna()
    t["confere"] = pd.Series(pd.NA, index=t.index, dtype="boolean")
    t.loc[preenchido, "confere"] = t.loc[preenchido, "nivel_site"].astype(int) == t.loc[preenchido, "nivel_baixado"]
    return t


def executar_conferencia() -> None:
    raiz = pathlib.Path(__file__).resolve().parent.parent
    dir_raw = raiz / "data" / "raw"
    dir_conf = raiz / "data" / "conferencia"
    dir_tabelas = raiz / "results" / "tabelas"
    dir_tabelas.mkdir(parents=True, exist_ok=True)

    # Semanas presentes nos dados (Serra; todos os municípios têm o mesmo calendário, ver e1_auditoria)
    se_serra = carregar_serie_ordenada(dir_raw / "3205002.csv")["SE"]
    semanas = sortear_semanas(se_serra)
    baixada = tabela_baixada(dir_raw, semanas)

    planilha = dir_conf / "niveis_site.csv"
    if not planilha.exists():
        dir_conf.mkdir(parents=True, exist_ok=True)
        modelo = baixada[["geocode", "municipio", "SE", "data_iniSE"]].copy()
        modelo["nivel_site"] = pd.NA
        modelo["observacao"] = ""
        modelo[COLUNAS_MANUAIS].to_csv(planilha, index=False)
        print(f"Planilha criada para preenchimento manual: {planilha}")

    manual = pd.read_csv(planilha)
    final = juntar_com_site(baixada, manual)
    final.to_csv(dir_tabelas / "e1_conferencia_infodengue.csv", index=False)

    n_pre = int(final["nivel_site"].notna().sum())
    n_ok = int(final["confere"].fillna(False).sum())
    print(f"Conferência InfoDengue: {n_pre}/{len(final)} semanas anotadas, {n_ok} conferem.")


# [/IA]


# [IA] Claude (Anthropic, Opus 5.5) - 08/12/2026 - Trecho desenvolvido com o auxílio de inteligência
# artificial, para dar mais agilidade à produção do trabalho: conferência do total anual de casos de Serra
# na API (cópia congelada) com o boletim de fechamento da Sesa-ES (Canal 3).
def totais_anuais(df: pd.DataFrame) -> pd.DataFrame:
    """Soma, por ano epidemiológico (SE // 100), as colunas `casos` (notificados) e `casprov` (prováveis)."""
    t = df.assign(ano=df["SE"] // 100).groupby("ano")[["casos", "casprov"]].sum()
    return t.astype(int).reset_index()


def comparar_com_boletim(totais: pd.DataFrame, boletim: pd.DataFrame) -> pd.DataFrame:
    """Junta os totais da API com os números do boletim e calcula as razões API / boletim."""
    b = boletim.copy()
    b["confirmados_boletim"] = b["confirmados_laboratorial"] + b["confirmados_clinico_epidemiologico"]
    b["notificados_menos_descartados_boletim"] = b["total_notificacoes"] - b["descartados"]
    t = b.merge(totais.rename(columns={"casos": "casos_api", "casprov": "casprov_api"}), on="ano", how="left")
    t["razao_casos_api_sobre_notificacoes"] = (t["casos_api"] / t["total_notificacoes"]).round(4)
    t["razao_casprov_api_sobre_nao_descartados"] = (
        t["casprov_api"] / t["notificados_menos_descartados_boletim"]).round(4)
    return t[["geocode", "municipio", "ano", "semanas", "data_extracao", "casos_api", "casprov_api",
              "total_notificacoes", "descartados", "notificados_menos_descartados_boletim",
              "confirmados_boletim", "razao_casos_api_sobre_notificacoes",
              "razao_casprov_api_sobre_nao_descartados", "boletim", "fonte"]]


def executar_conferencia_sesa() -> None:
    raiz = pathlib.Path(__file__).resolve().parent.parent
    boletim = pd.read_csv(raiz / "data" / "conferencia" / "sesa_boletim.csv")
    linhas = []
    for geocode in boletim["geocode"].unique():
        totais = totais_anuais(carregar_serie_ordenada(raiz / "data" / "raw" / f"{geocode}.csv"))
        linhas.append(comparar_com_boletim(totais, boletim[boletim["geocode"] == geocode]))
    final = pd.concat(linhas, ignore_index=True)
    dir_tabelas = raiz / "results" / "tabelas"
    dir_tabelas.mkdir(parents=True, exist_ok=True)
    final.to_csv(dir_tabelas / "e1_conferencia_sesa.csv", index=False)
    for _, r in final.iterrows():
        print(f"Conferência Sesa ({r['municipio']}, {r['ano']}): API {r['casos_api']} casos x boletim "
              f"{r['total_notificacoes']} notificações (razão {r['razao_casos_api_sobre_notificacoes']}).")


if __name__ == "__main__":
    executar_conferencia()
    executar_conferencia_sesa()
# [/IA]
