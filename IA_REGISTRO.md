# Registro de Uso de Inteligência Artificial (`IA_REGISTRO.md`)

Este documento registra o histórico de interações e o suporte de ferramentas de Inteligência Artificial utilizadas no desenvolvimento das etapas do trabalho, conforme as diretrizes da disciplina.

---

## Etapa 1: Aquisição e Congelamento de Dados

### 1. Script de Download Automatizado (`src/download.py`)
* **Ferramenta / Modelo:** Gemini (Google)
* **Data:** 2026-11-18
* **Descrição do Uso:** Assistência na estruturação do código em Python utilizando `requests` e `pandas` para consultar a API do IBGE (municípios do Espírito Santo), iterar sobre os geocodes para buscar as séries históricas de dengue no InfoDengue (2015–2025), salvar os arquivos brutos em `data/raw/` e calcular os hashes SHA-256 para a geração automática do manifesto (`data/MANIFEST.txt`).
* **Trechos afetados:** Estrutura completa do script `src/download.py`.

### 2. Script de Auditoria — Etapa 1 (`src/etapa01.py`)
- **Ferramenta / Modelo:** Gemini (Google)
- **Data:** 2026-11-20
- **Descrição do Uso:** Apoio na organização dos caminhos relativos via `pathlib`, leitura iterativa do `data/MANIFEST.txt` e dos CSVs em `data/raw/` com `pandas`, diagnóstico de ambiente no Windows (PEP 668 no `uv` e bloqueio de DLL do `pandas` no Python 3.15 até a adoção do `.venv-312`), discussão da lógica para semanas observadas (`set` em `SE`), duplicatas, semanas esperadas (`data_iniSE` em intervalos de 7 dias), transições válidas em ordem cronológica e estruturação da saída em lista de dicionários para `results/e1_auditoria.csv`.
- **Trechos afetados:** Função `criar_tabela()`, leitura do manifesto/CSV e lógica de cálculo/consolidação das métricas em `src/etapa01.py`.

## Etapa 3: Distribuição Estacionária

### 3. Módulo de cadeias de Markov e testes (`src/markov.py`, `tests/test_markov.py`)
- **Ferramenta / Modelo:** Claude (Anthropic), Sonnet 5.5
- **Data:** 2026-11-30
- **Descrição do Uso:** Desenvolvimento, com o auxílio de inteligência artificial e com o objetivo de dar mais agilidade à produção do trabalho, do código da distribuição estacionária por sistema linear com normalização (`pi_sistema_linear`), por método das potências com laço explícito e critério de parada em norma L1 (`pi_potencias`), do resíduo ‖πP − π‖₁ (`residuo_estacionario`) e da verificação de matriz estocástica (`verificar_estocastica`), com comentários explicativos. Desenvolvimento dos testes que reproduzem o valor de π da Tabela 1 do enunciado com a matriz P_ref, um exemplo 2×2 resolvido à mão e a checagem de que Pᵀ − I tem posto n − 1.
- **Validação:** Os resultados foram conferidos por testes automatizados (`pytest`): reprodução do π da Tabela 1 do enunciado com a matriz P_ref, concordância entre o sistema linear e o método das potências (a partir de e₁, e₄ e da distribuição uniforme) e um exemplo 2×2 resolvido à mão.
- **Trechos afetados:** Todo o `src/markov.py` e todo o `tests/test_markov.py` (marcados com `[IA]` ... `[/IA]`).

### 4. Conclusão da Etapa 3 (`src/markov.py`, `src/etapa03.py`, `tests/test_markov.py`)
- **Ferramenta / Modelo:** Claude (Anthropic), Sonnet 5.5
- **Data:** 2026-12-01
- **Descrição do Uso:** Desenvolvimento, com o auxílio de inteligência artificial e com o objetivo de dar mais agilidade à produção do trabalho, das funções de autovetor à esquerda (`pi_autovetor`), menor k com Pᵏ > 0 (`menor_k_positivo`), limite de Wielandt (`limite_wielandt`) e autovalores ordenados (`autovalores_ordenados`) em `src/markov.py`; do script `src/etapa03.py`, que calcula π por três métodos para Serra, Linhares e ES agregado, compara com a frequência empírica e gera `results/tabelas/e3_pi.csv`; e de testes adicionais para a Tabela 1 (autovalores, menor k, concordância do autovetor).
- **Validação:** Concordância entre os três métodos abaixo de 10⁻¹⁰ (verificada por `assert` no script e por testes), resíduo ‖πP − π‖₁ registrado e valores da Tabela 1 reproduzidos nos testes (`pytest`).
- **Revisão manual (2026-12-01):** Código e testes validados manualmente.
- **Trechos afetados:** Funções novas de `src/markov.py`, todo o `src/etapa03.py` e os testes novos de `tests/test_markov.py` (marcados com `[IA]` ... `[/IA]`).

## Etapa 4: Espectro e Convergência

### 5. Funções de espectro e `src/etapa04.py` (`src/markov.py`, `src/etapa04.py`, `tests/test_markov.py`)
- **Ferramenta / Modelo:** Claude (Anthropic), Sonnet 5.5
- **Data:** 2026-12-01
- **Descrição do Uso:** Desenvolvimento, com o auxílio de inteligência artificial e com o objetivo de dar mais agilidade à produção do trabalho, das funções de meia-vida (`meia_vida`), potência de matriz por quadrados sucessivos com laço explícito (`potencia_quadrados_sucessivos`), potência por diagonalização (`potencia_diagonalizacao`), número de condição κ₁(V) (`condicao_1`) e erro de convergência (`erro_convergencia`) em `src/markov.py`; do script `src/etapa04.py`, que calcula o espectro, a meia-vida, P⁵² por dois caminhos, κ₁(V) e os gráficos de convergência para Serra, Linhares e ES; e dos testes correspondentes (Tabela 1, traço, determinante, concordância entre métodos).
- **Validação:** Traço e determinante conferidos com os autovalores (verificados por `assert` no script e por testes), P⁵² obtida por dois caminhos independentes (quadrados sucessivos e diagonalização) e valores da Tabela 1 reproduzidos nos testes (`pytest`).
- **Revisão manual (2026-12-01):** Código e testes validados manualmente.
- **Trechos afetados:** Funções novas de `src/markov.py`, todo o `src/etapa04.py` e os testes novos de `tests/test_markov.py` (marcados com `[IA]` ... `[/IA]`).
