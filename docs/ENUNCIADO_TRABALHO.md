# Enunciado Oficial — Contratação de Energia de uma Distribuidora (PGENE585)

> **Entrega Oficial:** **18/12** · Enviar por e-mail para `kennyvinente@ufam.edu.br` · Título: `PGENE585 - Trabalho da disciplina`.
> **Diretriz do Relatório:** Não incluir parte teórica nem códigos implementados. Avaliam-se organização, clareza, escrita e formatação do documento.

---

## 1. Introdução e Dados Iniciais

Uma distribuidora ao final do **Ano 0** possui demanda de **100 MWm** e está **100% contratada**.
- Carga verificada no **Ano -1**: `97 MWm`
- Carga verificada no **Ano -2**: `99 MWm`

### Tabela 1 – Contratos remanescentes por tipo de leilão
| Ano | A-1 (MWm) | A-3 (MWm) | A-5 (MWm) | Total (MWm) | Preço Médio Ponderado (R$/MWh) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **0** | 20 | 30 | 50 | 100 | 102 |
| **1** | 10 | 30 | 40 | 80 | 112 |
| **2** | 5 | 30 | 40 | 75 | 98 |
| **3** | 0 | 15 | 30 | 45 | 107 |
| **4** | 0 | 0 | 30 | 30 | 89 |
| **5** | 0 | 0 | 15 | 15 | 91 |

### Tabela 2 – Informações dos leilões regulados
| Leilão | Início entrega após o leilão (ano) | Duração (anos) | Limite de repasse (R$/MWh) |
| :---: | :---: | :---: | :--- |
| **A-0** | 0 (no próprio ano) | 2 | VR do ano do leilão (`100 R$/MWh`) |
| **A-1** | 1 | 4 | Repasse total |
| **A-3** | 3 | 15 | **Total** até `2%` da demanda de 2 anos anteriores ao leilão; **VR do ano do leilão** para volumes superiores ao anterior |
| **A-5** | 5 | 30 | Repasse total |

### Tabela 3 – Preços projetados dos contratos nos leilões (R$/MWh)
| Leilão | Ano 0 | Ano 1 | Ano 2 | Ano 3 | Ano 4 | Ano 5 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A-0** | 113,00 | 98,00 | 103,00 | 89,00 | 104,00 | 104,00 |
| **A-1** | 107,00 | 99,00 | 103,00 | 105,00 | 54,00 | - |
| **A-3** | 98,00 | 103,00 | 55,00 | - | - | - |
| **A-5** | 74,00 | - | - | - | - | - |

---

## 2. Estratégias de Contratação (Volumes em MWm)

### Tabela 4 – Estratégia 1
| Leilão | Ano 0 | Ano 1 | Ano 2 | Ano 3 | Ano 4 | Ano 5 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A-0** | 0 | 6 | 10 | 3 | 1,12 | 0 |
| **A-1** | 20 | 5 | 30 | 15 | 15 | - |
| **A-3** | 2 | 5 | 9 | - | - | - |
| **A-5** | 18 | - | - | - | - | - |

### Tabela 5 – Estratégia 2
| Leilão | Ano 0 | Ano 1 | Ano 2 | Ano 3 | Ano 4 | Ano 5 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A-0** | 1 | 7 | 12 | 3 | 15 | 5 |
| **A-1** | 19 | 5 | 21 | 10 | 10 | - |
| **A-3** | 14 | 4 | 8 | - | - | - |
| **A-5** | 10 | - | - | - | - | - |

### Tabela 6 – Estratégia 3
| Leilão | Ano 0 | Ano 1 | Ano 2 | Ano 3 | Ano 4 | Ano 5 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A-0** | 0 | 6 | 5 | 3 | 5 | 5 |
| **A-1** | 16 | 12 | 21 | 9 | 10 | - |
| **A-3** | 25 | 5 | 6 | - | - | - |
| **A-5** | 13 | - | - | - | - | - |

---

## 3. Regras Financeiras e de Risco

1. **Incerteza:**
   - $\text{PLD}_t \sim \mathcal{N}(\mu = 100,\ \sigma = 33)$ R$/MWh.
   - Demanda: $D_t = 1{,}028 \cdot D_{t-1} + \xi_t$, com $\xi_t \sim U(-1{,}5;\ 1{,}5)$ MWm (partindo de $D_0 = 100$ MWm).
2. **Valor de Referência (VR):** constante igual a **`100 R$/MWh`**.
3. **Preço Mix (R$/MWh):** preço médio ponderado dos contratos vigentes em cada ano (remanescentes + novos contratos entregando naquele ano).
4. **Custos Repassáveis vs. Não Repassáveis:**
   - **Faixa de Repasse (`100%` a `105%` de $D_t$):** sobra vendida ao PLD; custo/crédito líquido entra na conta dos consumidores (perda da distribuidora = 0 nessa faixa).
   - **Sobrecontratação ($Q_t > 1{,}05 D_t$):** todo volume acima de $1{,}05 D_t$ é comprado ao **Mix** e vendido ao **PLD** vigente (pode ser ganho ou perda: $(M_t - \text{PLD}_t) \cdot (Q_t - 1{,}05 D_t) \cdot 8760$).
   - **Subcontratação ($Q_t < D_t$):** volume faltante $(D_t - Q_t)$ é comprado ao $\text{PLD}_t$, repassado ao consumidor a $\min(\text{PLD}_t, \text{VR})$ e sofre penalidade de $\max(\text{PLD}_t, \text{VR})$ — sempre perda para a distribuidora.
   - **Não Repasse Contratual:** custos referentes aos limites de repasse específicos da **Tabela 2** (A-0 limitado ao VR; A-3 limitado ao VR acima de 2% de $D_{t_{\text{leilão}}-2}$).

---

## 4. Implementação Computacional Solicitada

1. Calcular o **Preço Mix** de cada ano (`0` a `5` / `1` a `5`), em R$/MWh, para cada uma das 3 estratégias, identificando qual oferece preços médios mais vantajosos para a distribuidora e para os consumidores (justificar).
2. Para os **Cenários 1 e 2** abaixo:
   - **Tabela 7 – Cenário 1:**
     - Demanda (MWm): `0: 100,00`, `1: 102,78`, `2: 105,64`, `3: 108,53`, `4: 111,67`, `5: 114,71`
     - PLD (R$/MWh): `0: 135,00`, `1: 102,92`, `2: 97,70`, `3: 102,80`, `4: 103,68`, `5: 93,63`
   - **Tabela 8 – Cenário 2:**
     - Demanda (MWm): `0: 100,00`, `1: 101,53`, `2: 103,62`, `3: 105,65`, `4: 108,01`, `5: 110,67`
     - PLD (R$/MWh): `0: 135,00`, `1: 128,81`, `2: 78,90`, `3: 114,39`, `4: 105,00`, `5: 100,63`
   - Obter: (a) valor pago pelos consumidores por ano e total; (b) custos não repassáveis absorvidos pela distribuidora por ano e total; (c) análise comparativa para distribuidora e consumidor.
3. **Simulação Estocástica (100 cenários):**
   - Gerar **100 cenários** de pares $(\text{PLD}_t, D_t)$ para $t = 1, \dots, 5$ (PLD arredondado em 2 casas decimais; Demanda em 1 casa decimal; mesmos cenários nas 3 estratégias).
   - Para cada estratégia, calcular o custo não repassado nos 100 cenários, **valor esperado**, **variância**, **gráfico em ordem crescente**, **VaR (5%)** e **CVaR (5%)**, com análise comparativa para distribuidora e consumidor.
