# Cadeias de Markov e os níveis de alerta de dengue no Espírito Santo

Trabalho prático de Álgebra Linear (IFES – Campus Serra, 2026/2, Tema A, Prof. Fidelis Zanetti de Castro).

**Autores:** Danilo Sian Pimenta (20251bsi0051) e Rafael Almeida Deps Caldeira (20232bsi0441).

O trabalho modela a sequência semanal dos níveis de alerta de dengue do InfoDengue (1 = verde, 2 = amarelo,
3 = laranja, 4 = vermelho) como uma cadeia de Markov homogênea de primeira ordem. Os municípios analisados são:

- Serra (3205002), comum a todas as equipes;
- Linhares (3203205), escolhido pela dupla;
- o agregado do Espírito Santo, que soma as contagens dos 78 municípios.

O período vai da SE 201501 à SE 202553 (574 semanas). O relatório final está em
[`relatorio/relatorio.pdf`](relatorio/relatorio.pdf).

## Estrutura do repositório

| Pasta / arquivo | Conteúdo |
|---|---|
| `data/raw/` | Cópia congelada da API do InfoDengue: um CSV por município (78 arquivos), baixados em 18/11/2026 e sem edição |
| `data/MANIFEST.txt` | Data, URL, número de linhas e SHA-256 de cada arquivo de `data/raw/` |
| `data/ibge/` | População do Censo 2022 (IBGE, tabela 4709), baixada em 05/12/2026, com manifesto próprio |
| `data/conferencia/` | Dados da conferência: níveis lidos no portal do InfoDengue (`niveis_site.csv`) e casos do boletim de arboviroses da Sesa-ES (`sesa_boletim.csv`) |
| `src/markov.py` | Funções de Álgebra Linear usadas em todas as etapas: estimação, distribuição estacionária, espectro, potências, primeira passagem, cadeias absorventes, pontuações e testes |
| `src/etapa01.py` … `src/etapa08.py` | Um script por etapa do enunciado; cada um gera as tabelas e figuras da sua etapa |
| `src/conferencia_e1.py` | Conferência da Etapa 1 com o portal do InfoDengue e com o boletim da Sesa-ES |
| `src/download.py`, `src/download_populacao.py` | Scripts que baixaram os dados (executados uma vez; não fazem parte da regeneração) |
| `results/tabelas/`, `results/figuras/` | Tabelas (CSV) e figuras (PNG) geradas, com prefixo da etapa (`e1_` a `e8c_`) |
| `tests/test_markov.py` | Testes automatizados (`pytest`) |
| `run_all.py` | Regenera todas as tabelas e figuras, em ordem, a partir dos dados congelados |
| `relatorio/` | Relatório em LaTeX (classe ifes8): `relatorio.tex`, `referencias.bib` e o PDF compilado |
| `requirements.txt` | Versões exatas das bibliotecas (arquivo de ambiente) |
| `IA_REGISTRO.md` | Registro do uso de inteligência artificial no trabalho |

## Como reproduzir

Requisito: Python 3.12 (o trabalho usou o 3.12.3). No Windows (PowerShell), a partir da pasta do repositório:

```powershell
py -3.12 -m venv .venv-312
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv-312\Scripts\Activate.ps1
pip install -r requirements.txt
python run_all.py
python -m pytest
```

No Linux ou macOS, crie o ambiente com `python3.12 -m venv .venv-312` e ative-o com `source .venv-312/bin/activate`.
Os demais comandos são os mesmos.

- `python run_all.py` regenera todas as tabelas e figuras em cerca de 3,5 minutos, sem acessar a internet.
- `python run_all.py --limpo` apaga antes `results/tabelas/` e `results/figuras/`, para mostrar que tudo é
  regenerado do zero.
- `python -m pytest` executa 71 testes. Eles conferem os valores de referência do enunciado e a concordância
  entre métodos independentes, como o sistema linear, o método das potências e o autovetor para a
  distribuição estacionária.

Toda aleatoriedade usa a semente fixa `numpy.random.default_rng(2026)`.

## Dados congelados

O InfoDengue revisa semanas passadas, por isso os dados foram baixados uma única vez e salvos sem edição.
A cada execução, a Etapa 1 recalcula o SHA-256 de cada arquivo, compara com o `data/MANIFEST.txt` e informa
quantos conferem e quais divergem. Os scripts `src/download.py` e `src/download_populacao.py` ficam no
repositório apenas para documentar a coleta. Executá-los de novo baixaria dados possivelmente revisados e
mudaria os resultados.

## Etapas e saídas

| Etapa | Script | Principais saídas |
|---|---|---|
| 1. Auditoria dos dados e análise exploratória | `etapa01.py`, `conferencia_e1.py` | `e1_auditoria.csv`, `e1_conferencia_*.csv`, `e1_*.png` |
| 2. Estimação da matriz de transição e incerteza | `etapa02.py` | `e2_C_*.csv`, `e2_P_*.csv`, `e2_ep_*.csv`, `e2_heatmap_P_*.png` |
| 3. Distribuição estacionária | `etapa03.py` | `e3_pi.csv` |
| 4. Espectro, meia-vida e convergência | `etapa04.py` | `e4_espectro.csv`, `e4_convergencia_*.png` |
| 5. Permanência e primeira passagem | `etapa05.py` | `e5_*.csv`, `e5_geom_nivel4_*.png` |
| 6. Cadeia absorvente (amarelo → vermelho) | `etapa06.py` | `e6_*.csv`, `e6_neumann.png` |
| 7. Validação fora da amostra (2023–2025) | `etapa07.py` | `e7_pontuacoes.csv`, `e7_previsao_2024_*` |
| 8. Homogeneidade, ordem e comparação entre municípios | `etapa08.py` | `e8a_*`, `e8b_*`, `e8c_*` |

O Apêndice B do relatório liga cada comando aos arquivos que ele gera.

## Fontes dos dados

- InfoDengue (Fiocruz/FGV): API pública de alertas, <https://info.dengue.mat.br/>.
- IBGE: Censo Demográfico 2022, tabela 4709 (SIDRA).
- Secretaria de Estado da Saúde do Espírito Santo (Sesa-ES): Boletim de Arboviroses nº 52/2023 da Regional
  Metropolitana, usado só na conferência.

## Uso de inteligência artificial

O código e o relatório foram desenvolvidos pela dupla com o auxílio de inteligência artificial, para agilizar o
desenvolvimento do programa e do relatório. Cada uso está descrito em [`IA_REGISTRO.md`](IA_REGISTRO.md) e no
Apêndice A do relatório.
