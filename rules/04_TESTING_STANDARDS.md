# 🧪 04. Padrões de Testes Unitários e de Integração

A estabilidade e integridade matemática do sistema dependem de uma suíte de testes automatizados com execução rápida e alta confiabilidade.

---

## 1. Princípios de Testes no Projeto

1. **Test-First / Test-Accompanied:** Nenhuma nova regra de cálculo, pipeline ou página do aplicativo pode ser commitado sem o respectivo teste automatizado.
2. **Determinismo:** Os testes não podem depender de conectividade com a internet, serviços externos em nuvem ou estados não reprodutíveis.
3. **Isolamento de I/O:** Testes que criam ou leem arquivos devem obrigatoriamente utilizar a fixture `tmp_path` do pytest, evitando poluir o disco com artefatos de teste.

---

## 2. Tipos de Testes Obrigatórios

### 2.1. Testes Unitários (`tests/test_*.py`)
* Testam funções e métodos de forma atômica e isolada.
* **Exemplos Obrigatórios:**
  * `test_risk.py`: Validação de valor esperado, variância, VaR e CVaR, com casos de borda (amostra pequena, probabilidade inválida).
  * `test_settlement.py`: Validação da contabilização anual contra o exemplo resolvido da disciplina.

### 2.2. Testes de Integração (`tests/test_integration_*.py`)
* Validam o fluxo completo e a colaboração entre múltiplos componentes (dados $\to$ contabilização $\to$ risco $\to$ CSV e relatório).
* **Exemplos Obrigatórios:**
  * `test_integration_analysis.py`: Garante que a análise completa gera as tabelas, os gráficos e o relatório.
  * `test_app.py`: Garante que todas as páginas do aplicativo Streamlit abrem sem erro.

---

## 3. Critérios de Aceitação de Testes

* **Taxa de Aprovação:** **100% dos testes devem passar**. Falhas em testes são impeditivas para qualquer commit.
* **Comando de Verificação:**
  ```bash
  python -m pytest tests/ -v
  ```
* Se uma alteração quebrar um teste existente, a IA deve investigar a causa raiz: se a regra de negócio mudou propositalmente, o teste deve ser atualizado; caso contrário, a regressão no código deve ser corrigida imediatamente.
