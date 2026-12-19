# 🧠 MEMORY.md — Memória de Trabalho e Estado Ativo do Projeto (DOCUMENTO VIVO)

> 🔥 **DOCUMENTO VIVO DE ATUALIZAÇÃO MANDATÓRIA (LIVING MEMORY):**
> 1. **No Início:** Toda IA **DEVE** ler este arquivo imediatamente para obter consciência situacional instantânea de onde o projeto parou.
> 2. **A Cada Nova Tarefa:** Este arquivo **NÃO É ESTÁTICO**. Ele **DEVE SER ATUALIZADO** ao final de cada tarefa (janela deslizante de 3 a 5 itens, <= 120 linhas).

---

## 📌 1. Estado Atual do Sistema
* **Escopo Único:** Trabalho *Contratação de Energia de uma Distribuidora* — PGENE585 (PPGEE/UFAM, Prof. Dr. Kenny Vinente).
* **Prazo de Entrega:** **18/12** · Enviar por e-mail para `kennyvinente@ufam.edu.br` · Título: `PGENE585 - Trabalho da disciplina`.
* **Status:** Itens 1, 2 e 3 resolvidos. Relatório pronto em `report/Relatorio_PGENE585_Aldair_Azevedo.pdf` e `.docx` (14 páginas).
* **Quality Gate:** `python scripts/verify_quality.py` aprovado: isort, black, flake8 (0 avisos), regras Sonar e pytest (68/68).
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

### [Atividade 6] — Nome Fixo do Volume do Dev Container
* **Data:** 19/12/2026
* **O que foi feito:** Volume `vscode-state-energy-contracting-risk` declarado em `mounts` (montado em `~/.vscode-server/data/User`) e `Dockerfile` mínimo que cria a pasta com dono `vscode`. Mesmo padrão nos dois projetos da disciplina; criação do contêiner testada com a CLI `devcontainer`.
* **Atenção:** o volume com sufixo aleatório é criado pela extensão Dev Containers e só deixa de existir com `"dev.containers.stateVolume.enabled": false` no `settings.json` do usuário, antes do rebuild.
* **Arquivos Chave:** `.devcontainer/{devcontainer.json,Dockerfile}`, `README.md`.

### [Atividade 5] — Apresentação em Slides
* **Data:** 18/12/2026
* **O que foi feito:**
  - `presentation/gerar_slides.py` gera 18 slides em PPTX e PDF no padrão do `energy-demand-forecast`, com os números lidos do cálculo.
  - Downloads dos slides (PDF e PPTX) na Central de Downloads do aplicativo.
  - `presentation/` incluída no formatador, no linter e no Quality Gate.
* **Ao mudar resultados:** rodar de novo `python presentation/gerar_slides.py` (o teste compara o PPTX gravado com um novo cálculo).
* **Arquivos Chave:** `presentation/`, `src/ui/{app,charts}.py`, `tests/test_presentation.py`.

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
* **Arquivos Chave:** `README.md`, `src/ui/{app,views,workbench,components,interactive_charts}.py`, `src/pipelines/audit.py`, `tests/test_{app,audit}.py`.

### [Atividade 2] — Padronização do Repositório e Aplicativo Streamlit
* **Data:** 18/12/2026
* **O que foi feito:**
  - Estrutura igual à do `energy-demand-forecast`: `.devcontainer/`, `.githooks/`, `.streamlit/`, `LICENSE`, `SECURITY.md` e `streamlit_app.py`.
  - Aplicativo com Preço Mix, Cenários 1 e 2, simulação ajustável e downloads, validado no navegador e em `tests/test_app.py`.
  - `rules/` passou a descrever o escopo deste trabalho.
* **Arquivos Chave:** `streamlit_app.py`, `src/ui/*`, `tests/test_app.py`, `rules/*`.

* *(Compactada)* [Atividade 1] — 18/12/2026: Motor de cálculo, itens 1 a 3 e relatório final (`src/core/*`, `src/pipelines/*`, `docs/METODOLOGIA.md`).

---

## 🎯 3. Próximos Passos & Onde Parou
* **Onde parou:** apresentação em slides criada, disponível no aplicativo e commitada na `main`.
* **Próximos passos (usuário):** conferir e enviar o relatório ao professor.
* **Dev Container:** volume com nome fixo configurado, volume automático da extensão desativado no VS Code do usuário, contêiner reconstruído e volume antigo removido (19/12/2026).
* **Hooks:** usam o `python` ativo. No Windows, o Python do sistema não tem as dependências; faça o push pelo Dev Container ou com a `.venv` ativada.
