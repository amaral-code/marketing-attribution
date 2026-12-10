# Protocolo do projeto 26

Escrito e commitado **antes** de rodar qualquer modelo de atribuição. Mudanças vão para **Desvios**, no fim.

## Pergunta

A NovaTech gastou R$ 1,52 milhão em 7 canais em 4 anos. **Quanto da receita cada canal trouxe, e para onde mover 20% do orçamento?**

Cada modelo de atribuição dá uma resposta diferente. A pergunta de verdade é **qual resposta, seguida, aumenta a receita.**

## Por que simular as jornadas

O gerador não tem jornadas: cada lead tem um canal de origem e contagens (e-mails abertos, páginas vistas, webinar, pediu demo). As jornadas são montadas a partir desses campos reais ([premissas](premissas.md)), e o efeito de cada canal na venda é **plantado**. Isso permite comparar cada modelo com a verdade, o que não existe na vida real, onde atribuição nunca é validada contra o efeito causal.

## Modelos

| Modelo | Regra | Onde |
| --- | --- | --- |
| Primeiro toque | 100% para o primeiro canal da jornada | SQL (DuckDB) |
| Último toque | 100% para o último antes da venda | SQL |
| Linear | dividido igual entre os toques | SQL |
| **Markov** (1ª ordem) | efeito de remoção: quanto a chance de chegar à venda cai sem o canal | Python, próprio |
| **Shapley** | valor de Shapley dos canais, sendo o valor de um conjunto a taxa de venda das jornadas que usam exatamente esses canais | Python, próprio |

- O Markov é conferido contra um exemplo calculado à mão e contra uma simulação de passeio aleatório na mesma matriz.
- O Shapley é conferido pela propriedade de eficiência (a soma dá o total).

## Verdade

**Efeito de remoção verdadeiro** do canal c: a receita esperada com todos os canais menos a receita esperada sem o canal c. Sem o canal, quem chegou por c não chega, e os toques de c somem das outras jornadas. É calculado exatamente pelo modelo plantado, sem sorteio. As participações são normalizadas para somar 100%, como o Markov faz.

## Orçamento

**Regra de realocação, igual para todos os modelos:**

1. retorno de cada canal = receita atribuída ÷ custo;
2. tirar **20% do orçamento total** dos canais de pior retorno, começando pelo pior, no máximo metade do orçamento de cada um;
3. colocar tudo no canal de melhor retorno.

**Resposta ao gasto:** o volume de leads trazidos e de toques pagos de cada canal cresce com o gasto elevado a 0,7 (retornos decrescentes).

**Medida:** a variação da receita **verdadeira** esperada ao seguir a recomendação de cada modelo, contra a receita atual e contra a melhor realocação possível (busca nos mesmos 20%).

## Repetições

As jornadas e as vendas são sorteadas 50 vezes. Cada modelo roda em cada repetição, e os números são a média, com o intervalo de 2,5% a 97,5%.
