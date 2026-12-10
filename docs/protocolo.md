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

## Desvios

1. **Quem recebe o dinheiro pode, no máximo, dobrar o orçamento.** O protocolo mandava os 20% inteiros para o canal de melhor retorno. Na primeira rodada, todos os modelos mandaram R$ 303 mil para o e-mail, que custa R$ 52 mil: o canal seria multiplicado por 6,9, longe de onde a premissa de retornos decrescentes faz sentido. Com isso, todos os modelos acertaram e a comparação perdeu o sentido. Agora o dinheiro vai para os canais de melhor retorno em ordem, cada um no máximo dobrando. A busca pelo melhor possível usa o mesmo limite. A mudança foi decidida depois de ver essa primeira rodada.
2. **O Shapley usa o valor por subconjunto**, a receita das jornadas vendidas cujos canais estão todos dentro do conjunto (a versão usual em atribuição). O protocolo falava em taxa de venda das jornadas com exatamente aqueles canais, o que deixa conjuntos sem jornada indefinidos.
3. **2 cenários extras, decididos depois do protocolo.** Em **"sem armadilha"**, o Google Ads de quem pediu demo cai em qualquer ponto da jornada, e não no fim. Isso separa o efeito da posição do efeito da coocorrência. Em **"só convertidas"**, o CRM guardou só as jornadas de quem comprou, um erro comum de dados.
4. **A divisão das participações usa a receita vendida da repetição** como total, para que todos os modelos sejam comparáveis com a verdade normalizada.
5. **O painel é um CSV pronto para Tableau ou Power BI** (`painel/atribuicao.csv`, uma linha por cenário, repetição, modelo e canal), junto com 3 gráficos no README. Não publiquei um `.twbx` ou `.pbix`: o Tableau Public exige uma conta, e o Power BI Desktop exige a instalação do programa.
