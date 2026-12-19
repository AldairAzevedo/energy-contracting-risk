# Metodologia e Decisões de Interpretação

- **Disciplina:** PGENE585 – Transição Energética Sustentável e Mercados de Energia (PPGEE / UFAM)
- **Professor:** Prof. Dr. Kenny Vinente
- **Aluno:** Aldair da Silva Azevedo
- **Repositório:** [energy-contracting-risk](https://github.com/AldairAzevedo/energy-contracting-risk)
- **Aplicação Online:** [energy-contracting-risk-ufam.streamlit.app](https://energy-contracting-risk-ufam.streamlit.app/)

Este documento registra como cada regra do enunciado foi traduzida para o código. Ele não faz parte do relatório entregue, que segue a diretriz de não trazer teoria nem código.

## 1. Materiais do professor em `docs/`

| Arquivo | Como foi usado |
| :--- | :--- |
| `Contratação-ACR-(PGEEL).pdf` | Enunciado original. Todas as tabelas e regras saíram daqui. |
| `Exemplo_Contratacao_e_Risco.pdf` | Exemplo resolvido. Define a conta dos consumidores, o VaR e o CVaR. Os testes reproduzem suas perdas, pagamentos, VaR e CVaR. |
| `4 - Gerenciamento de Riscos de Mercado.pdf` | Cenários equiprováveis (1/N), variância, VaR e CVaR. |
| `3 - Formação do Preço, Contabilização e Liquidação da Energia.pdf` | Contexto do PLD e da liquidação. Não altera as fórmulas. |
| `ENUNCIADO_TRABALHO.md` | Transcrição do enunciado em Markdown. |

Os PDFs ficam só na máquina local (`docs/*.pdf` está no `.gitignore`), porque são material do professor.

O PDF original traz 24/11 como data de entrega. A data usada no projeto é 18/12.

## 2. Carteira e Preço Mix (`src/core/contracts.py`)

Um contrato comprado no ano `k` entrega de `k + prazo` até `k + prazo + duração - 1`:

| Leilão | Comprado no Ano 0, entrega nos anos |
| :---: | :--- |
| A-0 | 0 e 1 |
| A-1 | 1 a 4 |
| A-3 | 3 a 17 |
| A-5 | 5 a 34 |

O Preço Mix é a média dos preços dos contratos vigentes ponderada pelo volume.

## 3. Contabilização anual (`src/core/settlement.py`)

Com `Q` contratado, `D` demanda, `M` Preço Mix, `P` PLD e 8.760 horas:

| Parcela | Cálculo |
| :--- | :--- |
| Sobrecontratação | `max(0; Q - 1,05 D) × (M - P) × 8760` |
| Subcontratação | `max(0; D - Q) × [P - min(P; VR) + max(P; VR)] × 8760` |
| Não repasse do A-0 | `volume × max(0; preço - VR) × 8760` |
| Não repasse do A-3 | `max(0; volume - 2% D(k-2)) × max(0; preço - VR) × 8760` |
| Pagamento dos consumidores | contratos + saldo no curto prazo + penalidade - parcelas absorvidas |

Os volumes com repasse total no A-3 são 1,98, 1,94 e 2,00 MWm nos leilões dos Anos 0, 1 e 2.

## 4. Simulação (`src/pipelines/monte_carlo.py`)

- 100 cenários, Anos 1 a 5, semente 585, os mesmos para as três estratégias.
- A demanda é arredondada em 1 casa a cada ano, e o valor arredondado alimenta o ano seguinte.
- O PLD não é truncado. Há um valor negativo (-16,02 no Ano 1 do cenário 46), que não altera o custo não repassável de nenhuma estratégia.
- VaR 5%: custo na 95ª posição da ordem crescente. CVaR 5%: média das posições 96 a 100.
- Variância populacional (divisão por N), coerente com cenários equiprováveis.
- A simulação é repetida com as sementes 0 a 199 para verificar se a ordem das estratégias se mantém.

## 5. Decisões que o enunciado deixa em aberto

1. Os totais do Item 2 incluem o Ano 0, porque as Tabelas 7 e 8 trazem dados desse ano. Excluí-lo não muda a ordem das estratégias.
2. Não há desconto no tempo. Os valores são somados em termos nominais.
3. O não repasse contratual é somado às demais parcelas, sem abatimento quando há sobrecontratação.
