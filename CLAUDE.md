# Claude Code Guidelines & Directives

> **INSTRUÇÃO PRIMÁRIA:**
> Leia e siga estritamente todas as diretrizes definidas em [**`AGENTS.md`**](AGENTS.md), [**`MEMORY.md`**](MEMORY.md), [**`docs/ENUNCIADO_TRABALHO.md`**](docs/ENUNCIADO_TRABALHO.md) e no diretório [**`rules/`**](rules/README.md).

## 🚨 REGRAS CRÍTICAS & INVIOLÁVEIS (GIT & MEMÓRIA):
* **NUNCA EXECUTE `git push`**: O envio remoto é exclusivo do usuário (`AldairAzevedo`).
* **COMMITS APENAS SOB DEMANDA EXPLÍCITA**: A IA está proibida de fazer commits por conta própria; só commite quando o usuário pedir expressamente.
* **`MEMORY.md` É UM DOCUMENTO VIVO**: Toda tarefa concluída **DEVE obrigatoriamente atualizar o `MEMORY.md`** (adicionando a nova atividade e atualizando onde parou na janela deslizante).

## 📚 Arquivos de Regras Obrigatórios:
- `rules/01_ARCHITECTURE_SOLID.md`: Arquitetura Monolítica em camadas e POO com SOLID.
- `rules/02_CLEAN_CODE_ZERO_TRASH.md`: Clean Code, Zero Trash e foco exclusivo na Contratação de Energia.
- `rules/03_SONARQUBE_AND_QUALITY.md`: SonarQube compliance, complexidade <= 15, flake8 zero warnings.
- `rules/04_TESTING_STANDARDS.md`: Testes obrigatórios com pytest (100% passando).
- `rules/05_GIT_AND_COMMIT_POLICY.md`: Conventional Commits em português, só em nome do usuário.
- `rules/06_DOCUMENTATION_EVOLUTION.md`: Evolução mandatória do README.md a cada mudança.
- `rules/07_AGENT_MEMORY_POLICY.md`: Leitura e atualização do MEMORY.md (rolling buffer).

## 🎯 Escopo Exclusivo:
* **Contratação de Energia de uma Distribuidora & Gerenciamento de Riscos (VaR/CVaR, PLD e Monte Carlo)** — PGENE585 (PPGEE / UFAM).
* **Diretriz do Relatório Final:** Não incluir parte teórica nem códigos implementados no relatório entregue ao professor; foco em organização, clareza, escrita, tabelas, gráficos e justificativas analíticas (para a distribuidora e para os consumidores).

## 🛠️ Comandos Rápidos:
* Testes: `python -m pytest tests/ -v`
* Linter: `python -m flake8 src/ tests/ presentation/ scripts/ streamlit_app.py`
* Quality Gate: `python scripts/verify_quality.py`
* Aplicativo: `python -m streamlit run streamlit_app.py`
