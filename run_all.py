# [IA] Claude (Anthropic, Opus 5.5) - 05/12/2026 - Script desenvolvido com o auxílio de inteligência
# artificial, para dar mais agilidade à produção do trabalho: regenera, em ordem, todas as tabelas e
# figuras das Etapas 1 a 8 a partir dos dados congelados, sem acessar a internet.
"""Regenera todos os resultados do trabalho (results/tabelas e results/figuras).

Uso:
    python run_all.py           # sobrescreve os resultados existentes
    python run_all.py --limpo   # apaga results/tabelas e results/figuras antes, para provar
                                # que tudo é regenerado do zero

Trabalha somente com a cópia congelada em data/ (data/raw/ e data/ibge/). Os scripts de download
(src/download.py e src/download_populacao.py) NÃO são executados aqui.
"""
import pathlib
import shutil
import sys
import time

import matplotlib

matplotlib.use("Agg")   # gera as figuras em arquivo, sem abrir janelas

RAIZ = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "src"))

import conferencia_e1  # noqa: E402
import etapa01  # noqa: E402
import etapa02  # noqa: E402
import etapa03  # noqa: E402
import etapa04  # noqa: E402
import etapa05  # noqa: E402
import etapa06  # noqa: E402
import etapa07  # noqa: E402
import etapa08  # noqa: E402

# A ordem importa: a Etapa 2 lê a auditoria da Etapa 1, e as Etapas 3 a 8 leem as contagens da Etapa 2.
ETAPAS = [
    ("Etapa 1 - auditoria dos dados e gráficos exploratórios", etapa01.criar_tabela),
    ("Etapa 1 - conferência com o site do InfoDengue (10 semanas, semente 2026)",
     conferencia_e1.executar_conferencia),
    ("Etapa 1 - conferência com o boletim da Sesa-ES (Serra, 2023)", conferencia_e1.executar_conferencia_sesa),
    ("Etapa 2 - matrizes de contagem e de transição", etapa02.executar_etapa2),
    ("Etapa 3 - distribuição estacionária", etapa03.executar_etapa3),
    ("Etapa 4 - espectro e convergência", etapa04.executar_etapa4),
    ("Etapa 5 - permanência e primeira passagem", etapa05.executar_etapa5),
    ("Etapa 6 - cadeia absorvente", etapa06.executar_etapa6),
    ("Etapa 7 - validação fora da amostra", etapa07.executar_etapa7),
    ("Etapa 8 - homogeneidade, ordem e municípios", etapa08.executar_etapa8),
]


def main() -> None:
    dir_tabelas = RAIZ / "results" / "tabelas"
    dir_figuras = RAIZ / "results" / "figuras"

    if "--limpo" in sys.argv:
        for pasta in (dir_tabelas, dir_figuras):
            shutil.rmtree(pasta, ignore_errors=True)
        print("Resultados anteriores apagados (--limpo).")
    dir_tabelas.mkdir(parents=True, exist_ok=True)
    dir_figuras.mkdir(parents=True, exist_ok=True)

    inicio_total = time.perf_counter()
    for nome, funcao in ETAPAS:
        inicio = time.perf_counter()
        print(f"{nome} ...", flush=True)
        funcao()
        print(f"    concluída em {time.perf_counter() - inicio:.1f} s", flush=True)

    n_tab = len(list(dir_tabelas.glob("*.csv")))
    n_fig = len(list(dir_figuras.glob("*.png")))
    print(f"\nTudo regenerado em {time.perf_counter() - inicio_total:.1f} s: "
          f"{n_tab} tabelas em results/tabelas e {n_fig} figuras em results/figuras.")


if __name__ == "__main__":
    main()
# [/IA]
