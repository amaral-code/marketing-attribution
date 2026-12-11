# Atribuição de marketing · NovaTech

[![CI](https://github.com/amaral-code/marketing-attribution/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/marketing-attribution/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/amaral-code/marketing-attribution)](https://github.com/amaral-code/marketing-attribution/releases)

[English](README.en.md)

A NovaTech gastou **R$ 1,52 milhão em 7 canais** em 4 anos. Quanto da receita cada canal trouxe, e para onde mover 20% do orçamento?

Este projeto compara 5 modelos de atribuição (primeiro toque, último toque, linear, Markov e Shapley) com uma **verdade conhecida**, e mede quanto de receita se ganha seguindo cada um. É o projeto 26 da série.

## Como explicar em 1 minuto

1. **Problema:** cada modelo de atribuição dá uma resposta, e nenhum é conferido contra o efeito real dos canais. O último toque dá o crédito ao Google Ads de marca, que aparece no fim de quem já decidiu comprar.
2. **Decisão:** verdade plantada, 5 modelos (3 em SQL no DuckDB, Markov e Shapley implementados aqui) e todos julgados pela mesma regra de orçamento. Alternativas e custo em [docs/decisoes.md](docs/decisoes.md).
3. **Engenharia:** jornadas montadas dos campos reais dos 8.000 leads; Markov conferido à mão e por 20 mil passeios aleatórios; Shapley conferido à mão e pela soma; 50 repetições e 3 cenários; protocolo antes do código.
4. **Prova:** primeiro toque e Shapley trazem 100% do ganho possível; o último toque, 48%. Cortar metade do evento é a conclusão de 4 dos 5 modelos e da verdade.
5. **O que deu errado:** o Markov também caiu na armadilha (79%), por outro caminho. E a falha provocada "só jornadas convertidas", que deveria piorá-lo, não piorou: ele foi a 100%.

## Onde ele entra

```mermaid
flowchart LR
    G["01 gerador<br/>8.000 leads"] --> J["jornadas<br/>6,6 toques por lead"]
    J --> S["SQL no DuckDB<br/>primeiro, último, linear"]
    J --> M["Markov e Shapley"]
    S --> O["regra de orçamento<br/>20%"]
    M --> O
    O --> V["receita verdadeira"]
    V -.teste sorteado.-> P13["13 e 25"]
```

## O que rodou e onde

| Peça | Ferramenta | Onde roda | Por quê |
| --- | --- | --- | --- |
| Regras fixas | SQL no DuckDB ([regras.sql](sql/regras.sql)) | local e CI | o que um time de BI escreveria |
| Markov e Shapley | Python, NumPy | local e CI | conferidos à mão |
| Experimento | 3 cenários × 50 repetições | local, cerca de 4 min | a média de muitos sorteios |
| Painel | CSV para Tableau ou Power BI | `painel/atribuicao.csv` | uma linha por cenário, repetição, modelo e canal |

## Problema

- Cada modelo de atribuição dá uma resposta diferente, e na vida real nenhum é conferido contra o efeito de verdade de cada canal.
- O mais usado, o último toque, dá todo o crédito a quem aparece no fim da jornada.
- Na NovaTech, quem decidiu comprar busca a marca no Google e clica no anúncio. O Google Ads aparece no fim, mas quem vendeu foi a demonstração.

## Solução

| Etapa | O que foi feito |
| --- | --- |
| [Protocolo](docs/protocolo.md) | modelos, verdade, regra de realocação e métricas, **commitados antes do código** |
| [Jornadas](docs/premissas.md) | montadas a partir dos campos reais dos 8.000 leads do [gerador](https://github.com/amaral-code/novatech-data-generator): canal de origem, e-mails abertos, páginas vistas, webinar, pedido de demo. São 6,6 toques por lead. |
| Efeito plantado | cada canal tem um efeito conhecido na chance de venda; o Google Ads quase não tem (0,05) e é o **último toque de 77%** de quem pediu demo |
| Modelos | primeiro toque, último toque e linear em **SQL no DuckDB** ([regras.sql](sql/regras.sql)); **Markov** (efeito de remoção) e **Shapley** implementados aqui e conferidos à mão |
| Verdade | quanto a receita esperada cai sem cada canal, calculado pelo modelo plantado |
| Orçamento | a mesma regra para todos: tirar 20% dos canais de pior retorno e pôr nos de melhor retorno; medir a receita **verdadeira** que isso traz |
| Repetições | 50 sorteios de jornadas e vendas; 3 cenários |

O Markov foi conferido de 2 formas: contra um exemplo calculado à mão, e contra 20 mil passeios aleatórios na mesma matriz, com diferença abaixo de 0,6 ponto. O Shapley foi conferido à mão e pela soma, que fecha o total. São 8 testes no CI.

## Resultado

### 1. O último toque traz metade do ganho possível

![Ganho](imagens/1-ganho.png)

| Modelo | Ganho, em % do melhor possível | Erro médio na parte de cada canal | Parte dada ao Google Ads |
| --- | ---: | ---: | ---: |
| Primeiro toque | **100%** | 4,2 pontos | 21% |
| Shapley | **100%** | 5,2 pontos | 18% |
| Linear | 90% (79% a 100%) | 8,4 pontos | 14% |
| Markov | **79%** | 5,6 pontos | 22% |
| Último toque | **48%** (32% a 53%) | 13,0 pontos | **36%** |
| *Verdade* | | | *15%* |

- **O último toque tira R$ 189 mil do evento e põe no Google Ads.** Também corta o LinkedIn e a indicação, que nunca aparecem no fim da jornada.
- **O Markov cai na mesma armadilha, por um caminho diferente.** Ele aprende que do Google Ads se vai para a venda. Põe R$ 155 mil no Google Ads e só R$ 2 mil no webinar.
- **Sem a armadilha** (o Google Ads de quem pediu demo cai em qualquer ponto da jornada), **o Markov sobe para 100%**. O último toque fica em 48%, porque continua sem ver os canais do começo.
- **Acertar a decisão não é acertar a participação.** O Shapley erra a parte de cada canal em 5,2 pontos e mesmo assim chega ao mesmo orçamento que a verdade. A regra só olha a ordem do retorno, e o evento é tão mais caro por lead que sai em último em quase todo modelo.

![Participação](imagens/2-participacao.png)

### 2. A falha provocada que não aconteceu

Em muitos CRMs, só fica guardada a jornada de quem comprou. Sem as jornadas que não converteram, eu esperava que o Markov piorasse. **Não piorou: foi a 100% do ganho possível, e o erro caiu de 5,6 para 4,2 pontos.**

- Sem caminhos para o nulo, a chance de conversão vira 1.
- O efeito de remoção vira a parte das jornadas vendidas que passam pelo canal.
- Isso não depende da ordem, que era justamente o que enganava o Markov.

O resultado fica registrado como encontrado, e não como uma recomendação: com outras premissas, faltar jornada pode, sim, distorcer o Markov.

### 3. Recomendação: realocar 20% do orçamento

![Movimento](imagens/3-movimento.png)

| Canal | Custo por lead (4 anos) | Movimento recomendado |
| --- | ---: | ---: |
| **Evento** | **R$ 918** | **−R$ 289 mil** (metade do orçamento) |
| LinkedIn Ads | R$ 269 | −R$ 14 mil |
| Webinar | R$ 126 | **+R$ 120 mil** (dobra) |
| Orgânico | R$ 67 | +R$ 62 mil (dobra) |
| E-mail | R$ 35 | +R$ 52 mil (dobra) |
| Google Ads | R$ 157 | +R$ 38 mil |
| Indicação | R$ 47 | +R$ 32 mil (dobra) |

1. **Cortar metade do evento.** É a única conclusão que vale em 4 dos 5 modelos e na verdade.
2. **Pôr a maior parte no webinar**, que tem efeito forte (0,8) e custa 7 vezes menos por lead do que o evento.
3. **Não mover dinheiro para o Google Ads pelo último toque.** Aqui os modelos discordam de +R$ 38 mil a +R$ 189 mil. Antes de mover, testar: desligar o Google Ads de marca numa região ou semana sorteada, como no [projeto 13](https://github.com/amaral-code/ab-testing-campaigns).

Seguir a melhor realocação aumenta a receita esperada em **50%** (de 50,1% a 50,5% nas 50 repetições). **Esse tamanho vem das premissas**, sobretudo da resposta do volume ao gasto (expoente 0,7) aplicada a canais baratos que dobram. O que se pode levar para a vida real é a comparação entre os modelos, e não os 50%.

## Falhas e achados

| O que aconteceu | Como apareceu | O que mudou |
| --- | --- | --- |
| O último toque põe R$ 189 mil no Google Ads | armadilha plantada | recomendação: não mover dinheiro para o Google Ads sem teste sorteado |
| O Markov também cai na armadilha (79%) | mesmo cenário | sem a armadilha, vai a 100%: o problema é a posição |
| Todos os modelos mandavam R$ 303 mil para o e-mail, que custa R$ 52 mil | primeira rodada | cada canal no máximo dobra (desvio 1) |
| "Só jornadas convertidas" não piorou o Markov | falha provocada | registrado como encontrado, não como recomendação |

## Limites

- **A verdade é plantada.** Os números dizem quais modelos encontram um efeito conhecido, e não quanto cada canal vende na NovaTech.
- **A verdade é medida por remoção**, que é o que o Markov mede. Por isso o Markov leva vantagem quando as jornadas não enganam.
- **A resposta do volume ao gasto** (expoente 0,7) é uma premissa sem dado por trás, e ela decide o tamanho do ganho.
- **A realocação é grossa**: 20% do total, no máximo metade tirada e o dobro posto em cada canal. Com regras mais finas, os modelos se separariam mais.
- **O painel é um CSV** pronto para Tableau ou Power BI, e não um arquivo publicado (desvio 5).
- **Nenhum modelo de atribuição mede causa.** Para mover dinheiro com segurança, só um teste sorteado ([projeto 25](https://github.com/amaral-code/uplift-modeling-campaigns), [projeto 13](https://github.com/amaral-code/ab-testing-campaigns)).

## Como rodar

```bash
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt   # Linux/macOS: .venv/bin/pip
pytest -q                               # 8 testes
python -m atribuicao.experimento        # 3 cenários × 50 repetições: cerca de 4 min
python -m atribuicao.graficos           # imagens/ e painel/atribuicao.csv
```

Decisões: [docs/decisoes.md](docs/decisoes.md). Para usar com jornadas reais: [docs/runbook.md](docs/runbook.md).

## CI/CD

| Workflow | Quando | O que faz |
| --- | --- | --- |
| ci | push e pull request | ruff, 8 testes e uma repetição de ponta a ponta |
| release | tag `v*` | testa de novo e publica resultados, imagens, painel, SQL e documentos |
| Dependabot | todo mês | actions e pip |

## Licença

MIT
