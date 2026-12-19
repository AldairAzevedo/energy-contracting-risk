# 🤖 AI Agent Directive & Rules Guide (LEIA PRIMEIRO)

> **ATENÇÃO PARA QUALQUER MODELO DE IA, AGENTE AUTÔNOMO OU ASSISTENTE:**
> Este documento é o ponto de entrada mandatório deste repositório. Antes de planejar, codificar, refatorar ou executar comandos, você **DEVE** ler e aderir estritamente a todas as diretrizes aqui descritas e detalhadas no diretório [`rules/`](rules/README.md).

---

## 🚨 REGRAS CRÍTICAS & INVIOLÁVEIS (GIT & MEMÓRIA)

1. **A IA NUNCA DEVE EXECUTAR `git push`**: O envio para o repositório remoto (`origin` / GitHub) é **terminantemente proibido** para qualquer IA. Somente o usuário humano (`AldairAzevedo`) pode fazer o push.
2. **A IA SÓ PODE EXECUTAR `git commit` QUANDO SOLICITADA**: A IA está **proibida de fazer commits por iniciativa própria**. Ela só deve criar commits quando o usuário pedir expressamente (ex: *"faça o commit"*, *"pode comitar"*). Caso contrário, as alterações devem permanecer apenas na *working tree*.
3. **O ARQUIVO `MEMORY.md` É UM DOCUMENTO VIVO E OBRIGATÓRIO**: Toda IA deve ter a consciência de que o [`MEMORY.md`](MEMORY.md) **não é estático**. Ele **DEVE ser lido no início de cada sessão** e **DEVE ser obrigatoriamente atualizado ao término de cada tarefa** realizada no projeto (registrando o que foi feito, arquivos alterados e atualizando "Onde Parou"), respeitando a janela deslizante de 3 a 5 itens e limite de ~120 linhas.

---

## 📚 LEITURA OBRIGATÓRIA NO DIRETÓRIO `rules/`

Antes de executar qualquer tarefa, consulte os manuais em `rules/`:
1. `rules/01_ARCHITECTURE_SOLID.md`: Arquitetura em camadas (`src/core/`, `src/pipelines/`, `src/ui/`, `report/`) e POO com SOLID.
2. `rules/02_CLEAN_CODE_ZERO_TRASH.md`: Clean Code, Zero Trash e foco exclusivo no trabalho **Contratação de Energia de uma Distribuidora (PGENE585)**.
3. `rules/03_SONARQUBE_AND_QUALITY.md`: Complexidade ciclomática $\le 15$, tipagem estática com `typing`, PEP 8, Black/isort (100 caracteres), `flake8` com **0 erros e 0 warnings**.
4. `rules/04_TESTING_STANDARDS.md`: Testes unitários e de integração obrigatórios no `pytest` (100% passando).
5. `rules/05_GIT_AND_COMMIT_POLICY.md`: Commits apenas sob demanda expressa, Conventional Commits em português, proibição total de push.
6. `rules/06_DOCUMENTATION_EVOLUTION.md`: Atualização contínua do `README.md`.
7. `rules/07_AGENT_MEMORY_POLICY.md`: Leitura e atualização obrigatória do `MEMORY.md`.

---

## 🎯 Escopo Exclusivo do Projeto: Contratação de Energia de uma Distribuidora (PGENE585)

* **Disciplina:** PGENE585 – Transição Energética Sustentável e Mercados de Energia (PPGEE / UFAM) · Prof. Dr. Kenny Vinente.
* **Enunciado completo:** [`docs/ENUNCIADO_TRABALHO.md`](docs/ENUNCIADO_TRABALHO.md).
* **Problema:** Analisar o desempenho financeiro de uma distribuidora (demanda no Ano 0 = 100 MWm; Ano -1 = 97 MWm; Ano -2 = 99 MWm) ao longo de 5 anos sob **3 Estratégias de Contratação** nos leilões regulados (**A-0, A-1, A-3, A-5**), avaliando:
  1. **Preço Mix** anual (R$/MWh) de cada estratégia;
  2. **Cenários Determinísticos 1 e 2** (valor pago pelos consumidores, custos não repassáveis absorvidos pela distribuidora e análise comparativa);
  3. **Simulação Estocástica (100 cenários)** com $\text{PLD}_t \sim \mathcal{N}(100, 33)$ e $D_t = 1{,}028 D_{t-1} + \xi_t$, $\xi_t \sim U(-1{,}5; 1{,}5)$, calculando valor esperado, variância, gráfico ordenado crescente, **VaR (5%)** e **CVaR (5%)** dos custos não repassáveis.
* **Entrega:** Relatório técnico organizado e formatado no padrão UFAM/PPGEE (sem parte teórica e sem códigos no relatório), enviado até **18/12** para `kennyvinente@ufam.edu.br` com assunto **`PGENE585 - Trabalho da disciplina`**.
