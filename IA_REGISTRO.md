# Registro de Uso de Inteligência Artificial (`IA_REGISTRO.md`)

Este documento registra o histórico de interações e o suporte de ferramentas de Inteligência Artificial utilizadas no desenvolvimento das etapas do trabalho, conforme as diretrizes da disciplina.

## Links das Conversas Compartilhadas
* **Conversa — Gemini :** `<COLE_AQUI_O_LINK_DA_CONVERSA_1>`


---

## Etapa 1: Aquisição e Congelamento de Dados

### 1. Script de Download Automatizado (`src/download.py`)
* **Ferramenta / Modelo:** Gemini (Google)
* **Data:** 2026-11-18
* **Descrição do Uso:** Assistência na estruturação do código em Python utilizando `requests` e `pandas` para consultar a API do IBGE (municípios do Espírito Santo), iterar sobre os geocodes para buscar as séries históricas de dengue no InfoDengue (2015–2025), salvar os arquivos brutos em `data/raw/` e calcular os hashes SHA-256 para a geração automática do manifesto (`data/MANIFEST.txt`).
* **Validação:** Conferência da criação dos 78 arquivos CSV municipais em `data/raw/` e da integridade das colunas e hashes SHA-256 gravados em `data/MANIFEST.txt`.
* **Revisão manual (2026-11-18):** Código revisado e executado manualmente para congelamento da base de dados.
* **Trechos afetados:** Estrutura completa do script `src/download.py`.

### 2. Script de Auditoria e Visualização Exploratória — Etapa 1 (`src/etapa01.py`)
- **Ferramenta / Modelo:** Gemini (Google)
- **Datas:** 2026-11-20, 2026-11-23 e 2026-12-02
- **Descrição do Uso:** Apoio na organização dos caminhos relativos via `pathlib`, leitura iterativa do `data/MANIFEST.txt` e dos CSVs em `data/raw/` com `pandas`, diagnóstico de ambiente no Windows (PEP 668 no `uv` e bloqueio de DLL do `pandas` no Python 3.15 até a adoção do `.venv-312`), discussão da lógica para semanas observadas (`set` em `SE`), duplicatas, semanas esperadas (`data_iniSE` em intervalos de 7 dias), transições válidas em ordem cronológica e estruturação da saída em lista de dicionários para `results/tabelas/e1_auditoria.csv`. Em 2026-11-23, auxílio na criação da função de verificação de integridade SHA-256 (`calcular_sha256`) e dos gráficos exploratórios em escala de cinza (`grafico_serra` e `grafico_heatmap_nivel3`). Em 2026-12-02, correção dos diretórios de saída das figuras e tabelas para as subpastas oficiais `results/figuras/` e `results/tabelas/`.
- **Validação:** Conferência dos 78/78 hashes SHA-256 contra o manifesto, inspeção da tabela `e1_auditoria.csv` e verificação visual dos gráficos gerados em `results/figuras/`.
- **Revisão manual (2026-12-02):** Código revisado, caminhos ajustados e execução validada manualmente.
- **Trechos afetados:** Funções `grafico_serra()`, `grafico_heatmap_nivel3()`, `calcular_sha256()` e `criar_tabela()` em `src/etapa01.py` (marcados com `[IA]` ... `[/IA]`).

---

## Etapa 2: Estimação da Matriz de Transição e Suavização de Laplace

### 3. Matriz de Contagens, Estimação $\hat{P}$, Laplace e Mapas de Calor (`src/etapa02.py`)
- **Ferramenta / Modelo:** Gemini (Google)
- **Datas:** 2026-11-24, 2026-11-25, 2026-11-27 e 2026-12-02
- **Descrição do Uso:** Esclarecimento conceitual sobre matrizes estocásticas, evolução temporal $\pi^{(t+1)} = \pi^{(t)}P$, distribuição estacionária e suavização de Laplace ($\alpha = 0,5$). Apoio na implementação da função de contagem de transições consecutivas de 7 dias (`calcular_matriz_contagens`), estimação por máxima verossimilhança, erro-padrão e matriz suavizada (`estimar_matriz_transicao`), validação da propriedade estocástica com tolerância $10^{-12}$ (`verificar_estocastica`), cálculo de $\pi$ por sistema linear normalizado e impacto em norma $L_1$ (`distribuicao_estacionaria_sistema` e `impacto_suavizacao_l1`), além da exportação das tabelas CSV arredondadas em 6 casas decimais (`salvar_matriz_csv`), geração dos mapas de calor $4 \times 4$ em escala de cinza (`plotar_heatmap_transicao`) e orquestração principal (`executar_etapa2`) para Serra, Linhares e ES agregado.
- **Validação:** Conferência automática via `assert` garantindo que a soma de cada matriz de contagens $C$ coincide exatamente com `transicoes_validas` da Etapa 1, além da validação estocástica ($\hat{P} \ge 0$ e $\hat{P}\mathbf{1} = \mathbf{1}$ com tolerância $10^{-12}$).
- **Revisão manual (2026-12-02):** Código, tabelas CSV e mapas de calor revisados e validados manualmente.
- **Trechos afetados:** Funções `calcular_matriz_contagens()`, `estimar_matriz_transicao()`, `verificar_estocastica()`, `distribuicao_estacionaria_sistema()`, `impacto_suavizacao_l1()`, `salvar_matriz_csv()`, `plotar_heatmap_transicao()` e `executar_etapa2()` em `src/etapa02.py`.

---

## Etapa 3: Distribuição Estacionária

### 4. Módulo de cadeias de Markov e testes (`src/markov.py`, `tests/test_markov.py`)
- **Ferramenta / Modelo:** Claude (Anthropic), Sonnet 5.5
- **Data:** 2026-11-30
- **Descrição do Uso:** Desenvolvimento, com o auxílio de inteligência artificial e com o objetivo de dar mais agilidade à produção do trabalho, do código da distribuição estacionária por sistema linear com normalização (`pi_sistema_linear`), por método das potências com laço explícito e critério de parada em norma L1 (`pi_potencias`), do resíduo ‖πP − π‖₁ (`residuo_estacionario`) e da verificação de matriz estocástica (`verificar_estocastica`), com comentários explicativos. Desenvolvimento dos testes que reproduzem o valor de π da Tabela 1 do enunciado com a matriz P_ref, um exemplo 2×2 resolvido à mão e a checagem de que Pᵀ − I tem posto n − 1.
- **Validação:** Os resultados foram conferidos por testes automatizados (`pytest`): reprodução do π da Tabela 1 do enunciado com a matriz P_ref, concordância entre o sistema linear e o método das potências (a partir de e₁, e₄ e da distribuição uniforme) e um exemplo 2×2 resolvido à mão.
- **Trechos afetados:** Todo o `src/markov.py` e todo o `tests/test_markov.py` (marcados com `[IA]` ... `[/IA]`).

### 5. Conclusão da Etapa 3 (`src/markov.py`, `src/etapa03.py`, `tests/test_markov.py`)
- **Ferramenta / Modelo:** Claude (Anthropic), Sonnet 5.5
- **Data:** 2026-12-01
- **Descrição do Uso:** Desenvolvimento, com o auxílio de inteligência artificial e com o objetivo de dar mais agilidade à produção do trabalho, das funções de autovetor à esquerda (`pi_autovetor`), menor k com Pᵏ > 0 (`menor_k_positivo`), limite de Wielandt (`limite_wielandt`) e autovalores ordenados (`autovalores_ordenados`) em `src/markov.py`; do script `src/etapa03.py`, que calcula π por três métodos para Serra, Linhares e ES agregado, compara com a frequência empírica e gera `results/tabelas/e3_pi.csv`; e de testes adicionais para a Tabela 1 (autovalores, menor k, concordância do autovetor).
- **Validação:** Concordância entre os três métodos abaixo de 10⁻¹⁰ (verificada por `assert` no script e por testes), resíduo ‖πP − π‖₁ registrado e valores da Tabela 1 reproduzidos nos testes (`pytest`).
- **Revisão manual (2026-12-01):** Código e testes validados manualmente.
- **Trechos afetados:** Funções novas de `src/markov.py`, todo o `src/etapa03.py` e os testes novos de `tests/test_markov.py` (marcados com `[IA]` ... `[/IA]`).

---

## Etapa 4: Espectro e Convergência

### 6. Funções de espectro e `src/etapa04.py` (`src/markov.py`, `src/etapa04.py`, `tests/test_markov.py`)
- **Ferramenta / Modelo:** Claude (Anthropic), Sonnet 5.5
- **Data:** 2026-12-01
- **Descrição do Uso:** Desenvolvimento, com o auxílio de inteligência artificial e com o objetivo de dar mais agilidade à produção do trabalho, das funções de meia-vida (`meia_vida`), potência de matriz por quadrados sucessivos com laço explícito (`potencia_quadrados_sucessivos`), potência por diagonalização (`potencia_diagonalizacao`), número de condição κ₁(V) (`condicao_1`) e erro de convergência (`erro_convergencia`) em `src/markov.py`; do script `src/etapa04.py`, que calcula o espectro, a meia-vida, P⁵² por dois caminhos, κ₁(V) e os gráficos de convergência para Serra, Linhares e ES; e dos testes correspondentes (Tabela 1, traço, determinante, concordância entre métodos).
- **Validação:** Traço e determinante conferidos com os autovalores (verificados por `assert` no script e por testes), P⁵² obtida por dois caminhos independentes (quadrados sucessivos e diagonalização) e valores da Tabela 1 reproduzidos nos testes (`pytest`).
- **Revisão manual (2026-12-01):** Código e testes validados manualmente.
- **Trechos afetados:** Funções novas de `src/markov.py`, todo o `src/etapa04.py` e os testes novos de `tests/test_markov.py` (marcados com `[IA]` ... `[/IA]`).

---

## Etapa 5: Permanência e Primeira Passagem

### 7. Permanência média, distribuição geométrica, matriz M e fórmula de Kac (`src/markov.py`, `src/etapa05.py`)
- **Ferramenta / Modelo:** Gemini (Google)
- **Data:** 2026-12-02
- **Descrição do Uso:** Esclarecimento conceitual sobre permanência média esperada 1/(1 − p̂ᵢᵢ), distribuição geométrica das durações de corridas não censuradas, obtenção da matriz de primeira passagem M = (mᵢⱼ) por quatro sistemas lineares 3×3 e pela matriz fundamental Z = (I − P̂ + 1π)⁻¹, além da Fórmula de Kac (mⱼⱼ = 1/πⱼ). Implementação das funções `permanencia_media_teorica()`, `matriz_primeira_passagem_sistemas()`, `matriz_fundamental()` e `matriz_primeira_passagem_fundamental()` em `src/markov.py`, e criação do script `src/etapa05.py` com extração de corridas não censuradas, medição empírica de tempos de passagem 1 → 4 e 4 → 1, histograma comparativo do nível 4 em escala de cinza e exportação das tabelas CSV.
- **Validação:** Verificação automática via `assert` garantindo concordância entre os dois métodos de cálculo de M (sistemas 3×3 e matriz fundamental Z) e satisfação da Fórmula de Kac (mⱼⱼ = 1/πⱼ) com discrepância inferior a 10⁻¹⁰, além da conferência das tabelas e figuras geradas em `results/`.
- **Revisão manual (2026-12-02):** Código, asserções numéricas, tabelas CSV e gráficos revisados e validados manualmente.
- **Trechos afetados:** Funções novas no final de `src/markov.py` e todo o arquivo `src/etapa05.py` (marcados com `[IA]` ... `[/IA]`).

### 8. Testes da Etapa 5 (`tests/test_markov.py`)
- **Ferramenta / Modelo:** Claude (Anthropic), Opus 5.5
- **Data:** 2026-12-03
- **Descrição do Uso:** Desenvolvimento, com o auxílio de inteligência artificial e com o objetivo de dar mais agilidade à produção do trabalho, dos testes da Etapa 5: m₁₄ e m₄₁ da Tabela 1, fórmula de Kac (mⱼⱼ = 1/πⱼ), concordância entre a matriz M obtida por sistemas 3×3 e pela matriz fundamental Z, equação de primeiro passo, permanência média teórica e extração de corridas não censuradas e de tempos de primeira passagem em séries pequenas construídas à mão (inclusive com lacuna).
- **Validação:** Testes executados com `pytest` (29 testes aprovados).
- **Trechos afetados:** Bloco final de `tests/test_markov.py` (marcado com `[IA]` ... `[/IA]`).

---

## Etapa 6: Cadeia Absorvente

### 9. Partes (a) e (b) da Etapa 6 (`src/markov.py`, `src/etapa06.py`, `tests/test_markov.py`)
- **Ferramenta / Modelo:** Claude (Anthropic), Opus 5.5
- **Data:** 2026-12-03
- **Descrição do Uso:** Desenvolvimento, com o auxílio de inteligência artificial e com o objetivo de dar mais agilidade à produção do trabalho, das funções de cadeia absorvente em `src/markov.py` (`decompor_absorvente`, `matriz_fundamental_absorvente`, `tempo_absorcao`, `tempo_absorcao_sistema`, `variancia_absorcao`, `prob_absorcao` e `prob_absorcao_sistema`); do script `src/etapa06.py`, que calcula o tempo médio e o desvio-padrão até o primeiro vermelho (nível 4 absorvente) e a matriz B = NR (transientes {2, 3}, absorventes {1, 4}) para Serra, Linhares e ES; e dos testes correspondentes (Tabela 1, B·1 = 1, concordância entre inversa e sistema linear).
- **Validação:** B·1 = 1 e concordância entre inversa e sistema linear verificadas por `assert` no script; t conferido com m_i4 da Etapa 5; valores de t, variâncias e B da Tabela 1 reproduzidos nos testes (`pytest`, 38 testes aprovados).
- **Revisão manual (2026-12-03):** Código e testes validados manualmente.
- **Trechos afetados:** Funções novas de `src/markov.py`, todo o `src/etapa06.py` e os testes novos de `tests/test_markov.py` (marcados com `[IA]` ... `[/IA]`).

### 10. Partes (c) e (d) da Etapa 6 (`src/markov.py`, `src/etapa06.py`, `tests/test_markov.py`)
- **Ferramenta / Modelo:** Claude (Anthropic), Opus 5.5
- **Data:** 2026-12-03
- **Descrição do Uso:** Desenvolvimento, com o auxílio de inteligência artificial e com o objetivo de dar mais agilidade à produção do trabalho, das funções de intervalo de confiança binomial de Wilson (`intervalo_wilson`), erro da soma parcial da série de Neumann com laço explícito (`erros_serie_neumann`) e menor m com ‖Qᵐ‖∞ < 1 (`menor_m_norma_inf_menor_que_1`) em `src/markov.py`; das partes (c) e (d) de `src/etapa06.py` (extração de episódios que começam na entrada 1 → 2 e terminam na primeira visita a 1 ou 4, comparação com B e intervalo de 95%; convergência de Σ Qᵏ para N e gráfico em escala log); e dos testes correspondentes (episódios em séries construídas à mão, inclusive com lacuna, intervalo de Wilson e série de Neumann).
- **Validação:** Testes executados com `pytest` (45 testes aprovados); B ficou dentro do intervalo de 95% nos três cenários; erro da série de Neumann abaixo de 10⁻¹⁰ para K = 2000.
- **Revisão manual (2026-12-03):** Código e testes validados manualmente.
- **Trechos afetados:** Funções novas de `src/markov.py`, bloco das partes (c) e (d) de `src/etapa06.py` e os testes novos de `tests/test_markov.py` (marcados com `[IA]` ... `[/IA]`).

---

## Etapa 7: Validação Fora da Amostra

### 11. Parte 1 da Etapa 7: treino/teste e pontuações (`src/markov.py`, `src/etapa07.py`, `tests/test_markov.py`)
- **Ferramenta / Modelo:** Claude (Anthropic), Opus 5.5
- **Data:** 2026-12-03
- **Descrição do Uso:** Desenvolvimento, com o auxílio de inteligência artificial e com o objetivo de dar mais agilidade à produção do trabalho, das funções de contagem de transições válidas com filtro de período (`contar_transicoes`), previsão por potência de matriz (`prever_markov`) e pontuações de Brier multicategoria (`pontuacao_brier`) e logarítmica com piso de 10⁻⁶ (`pontuacao_log`) em `src/markov.py`; do script `src/etapa07.py`, que estima P̂ com as transições de 2015–2022, prevê as semanas de 2023–2025 em h ∈ {1, 4, 8} e compara a cadeia de Markov com persistência e climatologia para Serra e Linhares; e dos testes correspondentes, incluindo a contagem de transições em uma série pequena com lacuna construída à mão.
- **Validação:** Verificações por `assert` no script (cada previsão soma 1; nenhuma semana do teste no treino) e testes executados com `pytest` (51 testes aprovados).
- **Revisão manual (2026-12-03):** Código e testes validados manualmente.
- **Trechos afetados:** Funções novas de `src/markov.py`, todo o `src/etapa07.py` e os testes novos de `tests/test_markov.py` (marcados com `[IA]` ... `[/IA]`).

### 12. Parte 2 da Etapa 7: previsão de vermelho em 2024 (`src/etapa07.py`)
- **Ferramenta / Modelo:** Claude (Anthropic), Opus 5.5
- **Data:** 2026-12-03
- **Descrição do Uso:** Desenvolvimento, com o auxílio de inteligência artificial e com o objetivo de dar mais agilidade à produção do trabalho, das funções `serie_prevista_nivel4` e `plotar_2024` em `src/etapa07.py`, que montam, para cada semana-alvo de 2024, a probabilidade de nível 4 prevista 4 semanas antes (cadeia de Markov e climatologia) e o nível observado, gerando as tabelas `e7_previsao_2024_*.csv` e os gráficos `e7_previsao_2024_*.png` para Serra e Linhares (escala de cinza, semanas observadas em nível 4 sombreadas).
- **Validação:** Execução do script e inspeção visual dos gráficos; as previsões reutilizam `montar_previsoes`, que verifica por `assert` que cada previsão soma 1 e que nenhuma semana do teste entra no treino (`pytest`, 51 testes aprovados).
- **Revisão manual (2026-12-03):** Código e testes validados manualmente.
- **Trechos afetados:** Bloco da parte 2 em `src/etapa07.py` (marcado com `[IA]` ... `[/IA]`).

---

## Etapa 8: Homogeneidade, Ordem e Municípios

### 13. Parte (a) da Etapa 8: sazonalidade (`src/markov.py`, `src/etapa08.py`, `tests/test_markov.py`, `requirements.txt`)
- **Ferramenta / Modelo:** Claude (Anthropic), Opus 5.5
- **Data:** 2026-12-04
- **Descrição do Uso:** Desenvolvimento, com o auxílio de inteligência artificial e com o objetivo de dar mais agilidade à produção do trabalho, das funções de contagem de transições por semestre epidemiológico (`contar_transicoes_sazonais`) e do teste de homogeneidade por razão de verossimilhança em duas implementações independentes (`estatistica_G2`, pela fórmula do enunciado, e `estatistica_G2_scipy`, por tabelas de contingência em `scipy.stats.chi2_contingency`) em `src/markov.py`; do script `src/etapa08.py`, parte (a), que estima P̂_A (SE 1–26) e P̂_B (SE 27 em diante) para o ES agregado, aplica o teste G² contra o quantil 0,95 da qui-quadrado e calcula a matriz anual A = P̂_A²⁶ P̂_B²⁶ e sua distribuição estacionária; dos testes correspondentes; e inclusão de `scipy` no `requirements.txt`.
- **Validação:** Verificações por `assert` no script (C_A + C_B igual à matriz de contagens do ES da Etapa 2; G² e graus de liberdade iguais nas duas implementações; matrizes estocásticas) e testes executados com `pytest` (56 testes aprovados).
- **Revisão manual (2026-12-04):** Código e testes validados manualmente.
- **Trechos afetados:** Funções novas de `src/markov.py`, todo o `src/etapa08.py`, os testes novos de `tests/test_markov.py` (marcados com `[IA]` ... `[/IA]`) e a linha `scipy` do `requirements.txt`.

### 14. Parte (b) da Etapa 8: ordem da cadeia (`src/markov.py`, `src/etapa08.py`, `tests/test_markov.py`)
- **Ferramenta / Modelo:** Claude (Anthropic), Opus 5.5
- **Data:** 2026-12-04
- **Descrição do Uso:** Desenvolvimento, com o auxílio de inteligência artificial e com o objetivo de dar mais agilidade à produção do trabalho, das funções de contagem de triplas consecutivas (`contar_triplas`), montagem da cadeia de 2ª ordem como cadeia de 1ª ordem em 16 estados (`indice_par`, `matriz_segunda_ordem`), log-verossimilhanças das ordens 1 e 2 (`loglik_ordem1`, `loglik_ordem2`), BIC (`bic`) e marginais da distribuição de 16 estados (`marginais_pares`) em `src/markov.py`; da parte (b) de `src/etapa08.py`, que estima a cadeia de 2ª ordem de Serra, verifica a estrutura (i, j) → (j, k), compara as ordens pelo BIC (com duas formas de contar parâmetros) e calcula a distribuição estacionária de 16 estados por dois métodos e suas marginais; e dos testes correspondentes.
- **Validação:** Verificações por `assert` no script (linhas da matriz 16×16 estocásticas, estrutura (i, j) → (j, k), π de 16 estados igual por sistema linear e por autovetor) e testes executados com `pytest` (62 testes aprovados).
- **Revisão manual (2026-12-05):** Código e testes validados manualmente.
- **Trechos afetados:** Funções novas de `src/markov.py`, bloco da parte (b) de `src/etapa08.py` e os testes novos de `tests/test_markov.py` (marcados com `[IA]` ... `[/IA]`).

### 15. Parte (c) da Etapa 8: municípios e população (`src/download_populacao.py`, `src/etapa08.py`, `tests/test_markov.py`)
- **Ferramenta / Modelo:** Claude (Anthropic), Opus 5.5
- **Data:** 2026-12-05
- **Descrição do Uso:** Desenvolvimento, com o auxílio de inteligência artificial e com o objetivo de dar mais agilidade à produção do trabalho, do script de download único da população residente do Censo 2022 (`src/download_populacao.py`: API de agregados do IBGE, tabela 4709, variável 93, municípios do ES), congelada sem edição em `data/ibge/censo2022_populacao_es.json` com SHA-256 em `data/ibge/MANIFEST_populacao.txt`; da parte (c) de `src/etapa08.py` (`carregar_populacao`, com conferência do hash, `metricas_municipio` e `plotar_pi4_populacao`), que calcula π₄, |λ₂| e m₁₄ para os municípios elegíveis (pelo menos 5 semanas em cada nível e 400 transições válidas), gera o gráfico de π₄ contra a população com Serra e Linhares destacados e a tabela dos dez maiores π₄; e dos testes correspondentes.
- **Validação:** Verificações por `assert` no script (hash da população igual ao manifesto; contagem de transições igual à auditoria da Etapa 1; Serra e Linhares elegíveis) e testes executados com `pytest` (66 testes aprovados), incluindo a conferência de π₄, |λ₂| e m₁₄ de Serra com as Etapas 3, 4 e 5.
- **Revisão manual (2026-12-05):** Código e testes validados manualmente.
- **Trechos afetados:** Todo o `src/download_populacao.py`, bloco da parte (c) de `src/etapa08.py` e os testes novos de `tests/test_markov.py` (marcados com `[IA]` ... `[/IA]`).

---

## Reprodutibilidade

### 16. Script `run_all.py`
- **Ferramenta / Modelo:** Claude (Anthropic), Opus 5.5
- **Data:** 2026-12-05
- **Descrição do Uso:** Desenvolvimento, com o auxílio de inteligência artificial e com o objetivo de dar mais agilidade à produção do trabalho, do script `run_all.py`, que executa em ordem as funções principais das Etapas 1 a 8 a partir dos dados congelados (sem acessar a internet e sem rodar os scripts de download), mede o tempo de cada etapa e aceita a opção `--limpo` para apagar `results/tabelas` e `results/figuras` antes de regenerar.
- **Validação:** Execução de `python run_all.py --limpo` (cerca de 3,5 minutos): todas as 47 tabelas e 15 figuras foram regeneradas e ficaram idênticas às versionadas no repositório (`git status` sem diferenças em `results/`).
- **Revisão manual (2026-12-05):** Código validado manualmente.
- **Trechos afetados:** Todo o `run_all.py` (marcado com `[IA]` ... `[/IA]`).

### 17. Conferência da Etapa 1 com o site do InfoDengue (`src/conferencia_e1.py`, `run_all.py`, `tests/test_markov.py`)
- **Ferramenta / Modelo:** Claude (Anthropic), Opus 5.5
- **Data:** 2026-12-05
- **Descrição do Uso:** Desenvolvimento, com o auxílio de inteligência artificial e com o objetivo de dar mais agilidade à produção do trabalho, do script `src/conferencia_e1.py`, que sorteia com `numpy.random.default_rng(2026)` 10 semanas epidemiológicas dos dados congelados (as mesmas para Serra e Linhares), cria a planilha `data/conferencia/niveis_site.csv` para anotação manual do nível mostrado no site do InfoDengue e gera `results/tabelas/e1_conferencia_infodengue.csv` comparando o nível baixado pela API com o anotado; da inclusão desse passo no `run_all.py`; e dos testes correspondentes. A leitura dos níveis no site também foi feita com o auxílio da IA: o navegador abriu https://info.dengue.mat.br/alerta/3205002/dengue e https://info.dengue.mat.br/alerta/3203205/dengue (relatório de 28/11/2026) em 05/12/2026 e leu o nível de cada semana sorteada nas séries "Alerta Verde/Amarelo/Laranja/Vermelho" do gráfico da página.
- **Validação:** Testes executados com `pytest` (69 testes aprovados): sorteio reprodutível, 10 semanas distintas e marcação de `confere` como verdadeiro, falso ou vazio. Resultado da conferência: 20 de 20 semanas com o mesmo nível no site e na cópia congelada da API.
- **Revisão manual (2026-12-05):** Código, testes e níveis do site conferidos manualmente.
- **Trechos afetados:** Todo o `src/conferencia_e1.py`, a etapa nova de `run_all.py` e os testes novos de `tests/test_markov.py` (marcados com `[IA]` ... `[/IA]`).
