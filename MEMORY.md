# 🧠 MEMORY.md — Memória de Trabalho e Estado Ativo do Projeto (DOCUMENTO VIVO)

> 🔥 **DOCUMENTO VIVO DE ATUALIZAÇÃO MANDATÓRIA (LIVING MEMORY):**
> 1. **No Início:** Toda IA **DEVE** ler este arquivo imediatamente para obter consciência situacional instantânea de onde o projeto parou.
> 2. **A Cada Nova Tarefa:** Este arquivo **NÃO É ESTÁTICO**. Ele **DEVE SER ATUALIZADO** ao final de cada tarefa (janela deslizante de 3 a 5 itens, <= 120 linhas).

---

## 📌 1. Estado Atual do Sistema
* **Escopo Único:** Trabalho *Contratação de Energia de uma Distribuidora* — PGENE585 (PPGEE/UFAM, Prof. Dr. Kenny Vinente).
* **Prazo de Entrega:** **18/12** · Enviar por e-mail para `kennyvinente@ufam.edu.br` · Título: `PGENE585 - Trabalho da disciplina`.
* **Status:** Itens 1, 2 e 3 resolvidos. Relatório pronto em `report/Relatorio_PGENE585_Aldair_Azevedo.pdf` e `.docx` (15 páginas).
* **Quality Gate:** `python scripts/verify_quality.py` aprovado: isort, black, flake8 (0 avisos), regras Sonar e pytest (65/65).
* **Aplicativo:** `streamlit_app.py` (Streamlit + Plotly), no padrão visual do `energy-demand-forecast`: 4 análises, Bancada de Análise e Auditoria. Tema claro e escuro, sem tema fixo em `.streamlit/config.toml`.
* **JSON oficial:** `data/db/contracting_results.json`, conferido por `python -m src.main --check`, pelo aplicativo e pelos testes.
* **GitHub:** `https://github.com/AldairAzevedo/energy-contracting-risk.git`, branch `main`. Os PDFs do professor (`docs/*.pdf`) não são versionados.
* **Website:** `https://energy-contracting-risk-ufam.streamlit.app/`
* **GitHub About (sugestão):** Contratação de energia de uma distribuidora: Preço Mix, custos não repassáveis, Monte Carlo, VaR e CVaR. PGENE585 – PPGEE/UFAM.
* **Topics (sugestão):** `energy-markets`, `risk-management`, `monte-carlo`, `var`, `cvar`, `streamlit`, `python`.
* **Conclusão do trabalho:** consumidores, Estratégia 1 em todos os itens. Distribuidora, Estratégia 1 no Preço Mix, Estratégia 3 nos Cenários 1 e 2 e no valor esperado, Estratégia 2 em VaR e CVaR.
* **Regras de Git:** A IA está **PROIBIDA de fazer push** e **só faz commit quando o usuário pedir expressamente**. Commits saem só em nome do usuário, sem `Co-Authored-By`.

---

## 🕒 2. Últimas Atividades Realizadas (Janela Deslizante)

### [Atividade 4] — Revisão Final do Relatório
* **Data:** 18/12/2026
* **O que foi feito:**
  - Os três itens foram conferidos com o enunciado original e com um cálculo independente, sem divergência.
  - Conclusão com recomendação principal para a distribuidora: Estratégia 3, com a Estratégia 2 como alternativa de menor risco.
  - Figura 4 com rótulos de VaR e CVaR afastados das linhas, unidades presas aos números e menos espaço em branco.
* **Arquivos Chave:** `src/ui/{report,charts,docx_builder}.py`, `report/`, `tests/test_integration_analysis.py`.

### [Atividade 3] — Alinhamento Completo ao Padrão do `energy-demand-forecast`
* **Data:** 18/12/2026
* **O que foi feito:**
  - README refeito com as mesmas 7 seções, badges e diagrama dos hooks, sem captura de tela, como no trabalho anterior.
  - Aplicativo refeito com os componentes do trabalho anterior (barra de análises, cartões, legenda, terminal, downloads, bancada e auditoria).
  - `pyproject.toml`, `.flake8`, `.streamlit/`, `.gitignore`, `CLAUDE.md` e `tests/` no mesmo formato.
* **Diferença mantida:** não há `presentation/`. A entrega deste trabalho é o relatório em `report/`.
* **Arquivos Chave:** `README.md`, `src/ui/{app,views,workbench,components,interactive_charts}.py`, `src/pipelines/audit.py`, `tests/test_{app,audit}.py`.

### [Atividade 2] — Padronização do Repositório e Aplicativo Streamlit
* **Data:** 18/12/2026
* **O que foi feito:**
  - Estrutura igual à do `energy-demand-forecast`: `.devcontainer/`, `.githooks/`, `.streamlit/`, `LICENSE`, `SECURITY.md` e `streamlit_app.py`.
  - Aplicativo com Preço Mix, Cenários 1 e 2, simulação ajustável e downloads, validado no navegador e em `tests/test_app.py`.
  - `rules/` passou a descrever o escopo deste trabalho.
* **Arquivos Chave:** `streamlit_app.py`, `src/ui/*`, `tests/test_app.py`, `rules/*`.

### [Atividade 1] — Motor de Cálculo, Itens 1 a 3 e Relatório Final
* **Data:** 18/12/2026
* **O que foi feito:**
  - Motor em `src/core/` (carteira, limites de repasse, contabilização, risco) validado contra o exemplo resolvido do professor.
  - Itens 1 e 2 e Monte Carlo (100 cenários, semente 585) em `src/pipelines/`, com CSV e PNG em `results/`.
  - Relatório DOCX e PDF com a identidade visual do trabalho anterior (`energy-demand-forecast`), sem teoria e sem código.
  - Scripts de qualidade trazidos do trabalho anterior e decisões registradas em `docs/METODOLOGIA.md`.
* **Arquivos Chave:** `src/main.py`, `src/core/*`, `src/pipelines/*`, `src/ui/*`, `tests/*`, `docs/METODOLOGIA.md`.

### [Atividade 0] — Inicialização do Repositório & Padronização de IA
* **Data:** 18/12/2026
* **O que foi feito:**
  - Criada a estrutura inicial `energy-contracting-risk/` com governança completa (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `MEMORY.md`, `README.md`, `rules/` e `.gitignore`).
  - Transcritas integralmente em `docs/ENUNCIADO_TRABALHO.md` todas as tabelas (1 a 8), regras contratuais (A-0, A-1, A-3, A-5, VR = 100 R$/MWh, 100%–105%, subcontratação, não repasse) e parâmetros estocásticos (100 cenários, VaR/CVaR 5%).
* **Arquivos Chave:** `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `MEMORY.md`, `README.md`, `docs/ENUNCIADO_TRABALHO.md`.

---

## 🎯 3. Próximos Passos & Onde Parou
* **Onde parou:** relatório revisado, gerado de novo e commitado na `main`.
* **Próximos passos (usuário):** conferir e enviar o relatório ao professor e fazer o `git push`.
* **Hooks:** usam o `python` ativo. No Windows, o Python do sistema não tem as dependências; faça o push pelo Dev Container ou com a `.venv` ativada.
