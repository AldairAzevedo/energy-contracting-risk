# Sistema Monolítico de Contratação de Energia e Gerenciamento de Riscos (Distribuidora)

[![Python](https://img.shields.io/badge/Python-3.12-3776AB.svg?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Security: Policy](https://img.shields.io/badge/Security-Policy-brightgreen.svg)](SECURITY.md)
[![Code Style: Black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Imports: isort](https://img.shields.io/badge/%20imports-isort-%231674b1?style=flat&square)](https://pycqa.github.io/isort/)
[![Linter: Flake8](https://img.shields.io/badge/linter-flake8-green.svg)](https://flake8.pycqa.org/)
[![Tests: Pytest](https://img.shields.io/badge/tests-pytest-blue.svg)](https://docs.pytest.org/)

Aplicação acadêmica monolítica desenvolvida para a disciplina **PGENE585 – Transição Energética Sustentável e Mercados de Energia** (PPGEE / UFAM), com foco exclusivo no trabalho **Contratação de Energia de uma Distribuidora**. Compara **3 estratégias** de compra nos leilões regulados (**A-0**, **A-1**, **A-3** e **A-5**) por **Preço Mix**, **custos não repassáveis** e **pagamento dos consumidores**, com simulação de **Monte Carlo**, **VaR** e **CVaR (5%)**.

---

## 1. Visão Geral da Arquitetura

O sistema implementa uma arquitetura **monolítica moderna 100% em Python**, combinando Programação Orientada a Objetos (**POO**), princípios **SOLID**, design limpo (**Clean Code**) e uma interface reativa em **Streamlit + Plotly**, com tema claro e escuro e layout responsivo.

```
energy-contracting-risk/
├── .devcontainer/            # Ambiente de desenvolvimento em contêiner (Python 3.12)
├── .githooks/                # Hooks pré-commit e pré-push para garantia de qualidade
├── .streamlit/               # Configuração do servidor Streamlit
├── data/
│   └── db/                   # Persistência JSON (contracting_results)
├── docs/                     # Enunciado transcrito e metodologia
├── presentation/             # Apresentação em slides (PPTX e PDF)
├── report/                   # Relatório final (DOCX e PDF) e brasão da UFAM
├── results/                  # Tabelas (CSV) e figuras renderizadas em 300 DPI
├── rules/                    # Diretrizes obrigatórias de governança para IAs (SOLID, Clean Code, Git)
├── scripts/                  # Scripts utilitários de formatação e verificação de qualidade
├── src/
│   ├── core/                 # Domínio: contratos, limites de repasse, contabilização, risco e dados do enunciado
│   ├── pipelines/            # Itens 1 e 2, Monte Carlo, análise integrada, exportação e auditoria
│   ├── ui/                   # Dashboard Streamlit, Bancada de Análise, gráficos e geração do relatório
│   ├── utils/                # Gravação de CSV e I/O atômico JSON
│   └── main.py               # Linha de comando: gera tabelas, figuras e relatório
├── tests/                    # Suíte completa de testes unitários e de integração (68 testes)
├── streamlit_app.py          # Ponto de entrada para Streamlit Community Cloud
├── .flake8                   # Configuração do linter estático e complexidade Sonar
├── pyproject.toml            # Configuração unificada do Black, isort e pytest
├── requirements.txt          # Dependências do projeto
├── MEMORY.md                 # Memória persistente de atividades recentes (rolling buffer)
└── README.md                 # Este guia de operação
```

---

## 2. Motor de Contratação & Resultados (`data/db/`)

Os resultados oficiais são persistidos de forma atômica em `data/db/contracting_results.json` e conferidos com um novo cálculo pela auditoria do aplicativo, pela linha de comando e pelos testes.

- **Regras do Enunciado (`src/core/`):**
  - _Contratos:_ cada leilão tem prazo de entrega e duração próprios, somados aos contratos remanescentes.
  - _Repasse:_ faixa de 100% a 105% da demanda, Valor de Referência de 100 R$/MWh e limites próprios dos leilões A-0 e A-3.
  - _Contabilização:_ sobrecontratação, subcontratação, não repasse contratual e pagamento dos consumidores.
- **3 Itens do Trabalho (`src/pipelines/`):** Preço Mix nos Anos 0 a 5, Cenários 1 e 2 de demanda e PLD, e 100 cenários de Monte Carlo com semente fixa (`585`), iguais para as três estratégias.

**Melhor estratégia por item:**

| Item | Distribuidora | Consumidores |
| :--- | :---: | :---: |
| 1. Preço Mix | Estratégia 1 | Estratégia 1 |
| 2. Cenário 1 | Estratégia 3 | Estratégia 1 |
| 2. Cenário 2 | Estratégia 3 | Estratégia 1 |
| 3. Valor esperado | Estratégia 3 | Estratégia 1 |
| 3. VaR e CVaR de 5% | Estratégia 2 | Estratégia 1 |

**Custo não repassável nos 100 cenários (R$ milhões, Anos 1 a 5):**

| Medida | Estratégia 1 | Estratégia 2 | Estratégia 3 |
| :--- | :---: | :---: | :---: |
| Valor esperado | 2,63 | 2,58 | 1,74 |
| Variância (R$ milhões)² | 8,48 | 7,12 | 21,87 |
| VaR 5% | 7,97 | 6,75 | 10,46 |
| CVaR 5% | 10,11 | 8,82 | 11,51 |

As fórmulas e as decisões de interpretação estão em [`docs/METODOLOGIA.md`](docs/METODOLOGIA.md), e o enunciado em [`docs/ENUNCIADO_TRABALHO.md`](docs/ENUNCIADO_TRABALHO.md).

---

## 3. Instalação e Configuração

### 3.1. Ambiente Recomendado: Dev Container (Docker)

O repositório inclui [`.devcontainer/devcontainer.json`](.devcontainer/devcontainer.json) e um `Dockerfile` mínimo: imagem `mcr.microsoft.com/devcontainers/python:1-3.12-bookworm` (Debian 12 + **Python 3.12**), extensões Python/Pylance/SonarLint e instalação automática do `requirements.txt` na criação do contêiner. A porta **8501** (Streamlit) é encaminhada para o host e o contêiner recebe o nome fixo **`energy-contracting-risk`** (`runArgs`).

```bash
# VS Code: Ctrl+Shift+P -> "Dev Containers: Reopen in Container"
# ou pela CLI oficial (npm install -g @devcontainers/cli):
devcontainer up --workspace-folder .
```

O estado do VS Code no contêiner (histórico local e armazenamento das extensões) fica no volume **`vscode-state-energy-contracting-risk`**, que sobrevive ao rebuild. A extensão Dev Containers também cria, por padrão, um volume próprio com sufixo aleatório (`vscode-state-energy-contracting-risk-<hash>`), e esse nome não é configurável. Para ficar só com o volume de nome fixo, adicione ao `settings.json` **do usuário** no VS Code, antes do rebuild:

```json
"dev.containers.stateVolume.enabled": false
```

O Streamlit **não** sobe automaticamente; execute-o quando precisar (seção 4.1). Após alterar o `requirements.txt` ou a pasta `.devcontainer/`, use **Dev Containers: Rebuild Container**.

### 3.2. Instalação Manual

```bash
pip install -r requirements.txt
```

---

## 4. Como Executar a Aplicação

### 4.1. Dashboard Web Interativo (Streamlit)

```bash
python -m streamlit run streamlit_app.py
```

A interface carregará com 2 módulos de navegação:

1. **Contratação e Risco (PGENE585):** barra no topo com as 4 análises (`Item 1 · Preço Mix`, `Item 2 · Cenário 1`, `Item 2 · Cenário 2`, `Item 3 · Monte Carlo`), critério de classificação, indicadores, gráfico com seleção de estratégias, tabela de classificação e **Bancada de Análise** em 3 abas (**Diagnóstico**, **Laboratório de Parâmetros** e **Comparação dos Itens**).
2. **Auditoria Técnica (JSON):** confere o arquivo `contracting_results.json` com um novo cálculo e permite inspecioná-lo.

O tema segue o do sistema e pode ser trocado no menu **⋮ → Settings**. A barra lateral traz a **Central de Downloads** e o **Terminal de Execução**.

### 4.2. Executar via Terminal (CLI)

```bash
# Gera tabelas, figuras, JSON e relatório (o PDF exige Microsoft Word no Windows)
python -m src.main

# Gera tudo, menos o PDF
python -m src.main --sem-pdf

# Confere o JSON gravado com um novo cálculo
python -m src.main --check

# Gera a apresentação em PPTX e PDF (o PDF exige Microsoft PowerPoint no Windows)
python presentation/gerar_slides.py
```

---

## 5. Qualidade de Código, Linting, Formatação e Testes (SonarQube Ready)

O projeto adota uma esteira completa de engenharia de software para garantir conformidade estrita com o **SonarQube**, **PEP 8** e cobertura de **testes automatizados**.

### 5.1. Ferramentas Utilizadas

| Ferramenta   | Propósito Técnico                                                                                                   |
| :----------- | :------------------------------------------------------------------------------------------------------------------ |
| **`black`**  | Formatador determinístico de código (estilo Prettier para Python), configurado para 100 caracteres.                 |
| **`isort`**  | Organizador e ordenador semântico de imports em blocos (built-in, terceiros e locais).                              |
| **`flake8`** | Linter estático que verifica aderência à PEP 8 e penaliza complexidade ciclomática elevada (`max-complexity = 12`). |
| **`sonar_check`** | Script AST (`scripts/sonar_check.py`) que bloqueia literais duplicados (`S1192`), exceções redundantes (`S5713`), `dict()` (`S7498`) e ternários aninhados (`S3358`). |
| **`pytest`** | Framework de testes unitários (contabilização e risco) e testes de integração (análise completa e aplicativo).                  |

---

### 5.2. Comandos Disponíveis para o Desenvolvedor

#### 🎨 1. Formatar Código Automaticamente

Aplica o `isort` e o `black` em todos os módulos Python do projeto em um único comando:

```bash
python scripts/format_code.py
```

#### 🔍 2. Verificar Quality Gate Completo (Sem Modificar Arquivos)

Executa a validação de imports, formatação, análise estática e todos os testes:

```bash
python scripts/verify_quality.py
```

#### 🧪 3. Executar Apenas os Testes Automatizados

```bash
python -m pytest tests/ -v
```

#### 📋 4. Executar Apenas o Linter Estático (Flake8)

```bash
python -m flake8 src/ tests/ presentation/ scripts/ streamlit_app.py
```

---

### 5.3. Automação de Qualidade no Git (Pre-Commit & Pre-Push Hooks)

Para garantir que nenhum código com erro de sintaxe, complexidade excessiva ou falha em testes seja gravado ou enviado ao GitHub, configuramos dois **Git Hooks automatizados**:

```mermaid
flowchart TD
    subgraph CommitFlow ["Fluxo Local: git commit"]
        COMMIT["git commit"] --> HOOK_C[".githooks/pre-commit"]
        HOOK_C --> CHECK_C["python scripts/verify_quality.py"]
        CHECK_C -->|Falha| BLOCK_C["❌ Commit Cancelado"]
        CHECK_C -->|100% OK| ALLOW_C["✅ Commit Realizado"]
    end

    subgraph PushFlow ["Fluxo Remoto: git push"]
        PUSH["git push"] --> HOOK_P[".githooks/pre-push"]
        HOOK_P --> CHECK_P["python scripts/verify_quality.py"]
        CHECK_P -->|Falha| BLOCK_P["❌ Push Cancelado"]
        CHECK_P -->|100% OK| ALLOW_P["🚀 Envio ao GitHub Autorizado"]
    end
```

- **Pre-Commit Hook (`.githooks/pre-commit`):** Executa automaticamente a cada `git commit`, validando `isort`, `black`, `flake8` e `pytest`. Se houver falha, o commit é abortado imediatamente.
- **Pre-Push Hook (`.githooks/pre-push`):** Executa automaticamente a cada `git push`, servindo como segunda barreira de proteção antes do código atingir o repositório remoto no GitHub.
- **Ativação dos Hooks:**
  ```bash
  git config core.hooksPath .githooks
  ```

Os hooks usam o `python` ativo, que precisa ter as dependências do `requirements.txt`. O Dev Container já vem pronto para isso.

---

## 6. Governança e Regras para IAs

As diretrizes detalhadas de arquitetura, POO com SOLID, Zero Trash, testes e controle de versão estão formalizadas no diretório [`rules/`](rules/README.md) e no ponto de entrada [`AGENTS.md`](AGENTS.md):

- [`rules/01_ARCHITECTURE_SOLID.md`](rules/01_ARCHITECTURE_SOLID.md): Arquitetura monolítica em camadas e SOLID.
- [`rules/02_CLEAN_CODE_ZERO_TRASH.md`](rules/02_CLEAN_CODE_ZERO_TRASH.md): Clean Code, legibilidade e política de zero resíduos.
- [`rules/03_SONARQUBE_AND_QUALITY.md`](rules/03_SONARQUBE_AND_QUALITY.md): Conformidade SonarQube e complexidade ciclomática.
- [`rules/04_TESTING_STANDARDS.md`](rules/04_TESTING_STANDARDS.md): Testes unitários e de integração obrigatórios.
- [`rules/05_GIT_AND_COMMIT_POLICY.md`](rules/05_GIT_AND_COMMIT_POLICY.md): Conventional Commits e **proibição total de push pela IA**.
- [`rules/06_DOCUMENTATION_EVOLUTION.md`](rules/06_DOCUMENTATION_EVOLUTION.md): **Evolução mandatória do README.md** a cada mudança.
- [`rules/07_AGENT_MEMORY_POLICY.md`](rules/07_AGENT_MEMORY_POLICY.md): **Memória Viva (Living Memory & Rolling Buffer)** via [`MEMORY.md`](MEMORY.md) com atualização mandatória a cada tarefa.

---

## 7. Licença e Autor

- **Licença:** [MIT](LICENSE) © 2026 Aldair da Silva Azevedo.
- **Autor:** **Aldair da Silva Azevedo** ([LinkedIn](https://www.linkedin.com/in/aldair-azevedo/) | [GitHub](https://github.com/AldairAzevedo)).
