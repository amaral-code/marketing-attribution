# Decisões

O [protocolo](protocolo.md) foi commitado antes do código, e as [premissas](premissas.md) das jornadas e do efeito de
cada canal também. Este arquivo junta o que foi decidido, as alternativas e o custo de cada escolha.

## O que foi decidido

| Decisão | Motivo |
| --- | --- |
| Verdade plantada, com um efeito conhecido por canal | na vida real nenhum modelo de atribuição é conferido contra o efeito de verdade |
| Jornadas montadas dos campos reais dos 8.000 leads | canal de origem, e-mails, páginas, webinar e demo vêm do gerador |
| Uma armadilha de propósito: Google Ads de marca no fim de 77% das jornadas com demo | é o caso em que o último toque engana |
| 5 modelos: primeiro, último, linear (SQL no DuckDB), Markov e Shapley | os 3 de regra fixa que o mercado usa e os 2 baseados em dados |
| Julgar pela decisão de orçamento, e não só pela participação | o que importa é para onde vai o dinheiro |
| 50 repetições e 3 cenários | um sorteio só seria sorte |

## Alternativas e custo

| Pergunta | Escolhido | Alternativas | O que custou a escolha |
| --- | --- | --- | --- |
| Modelos com dados | Markov (efeito de remoção) e Shapley | regressão logística por canal; atribuição por posição (40/20/40); modelos com tempo de decaimento | Não testados: a comparação cobre os mais usados, não todos |
| Implementação | Markov e Shapley escritos aqui, conferidos à mão e por 20 mil passeios aleatórios | bibliotecas prontas (ChannelAttribution) | Mais código para manter, em troca de saber exatamente o que cada um calcula |
| Verdade | queda da receita esperada sem o canal | efeito marginal de um real a mais | A remoção é o que o Markov mede: ele leva vantagem quando as jornadas não enganam |
| Regra de orçamento | 20% dos piores para os melhores, cada canal no máximo dobrando | otimização contínua do retorno; regra por canal | Grossa: os modelos se separariam mais com uma regra fina |
| Resposta do volume ao gasto | expoente 0,7 | linear; curva saturada ajustada | Sem dado por trás; decide o tamanho do ganho (50%), não a ordem dos modelos |
| Painel | CSV pronto para Tableau ou Power BI | `.twbx` no Tableau Public; `.pbix` | Não há painel publicado; exigiria conta ou instalação |

## Desvios

Registrados no [protocolo](protocolo.md#desvios):

1. Quem recebe dinheiro pode no máximo dobrar o orçamento: sem isso, todos mandavam R$ 303 mil para o e-mail, que
   custa R$ 52 mil, e a comparação perdia o sentido. Decidido depois de ver a primeira rodada.
2. O Shapley usa a receita das jornadas vendidas cujos canais estão no subconjunto.
3. Dois cenários extras: "sem armadilha" e "só convertidas".
4. As participações usam a receita vendida da repetição como total.
5. O painel é um CSV.

## O que não aconteceu

A falha provocada "só jornadas convertidas" deveria piorar o Markov. Não piorou: foi a 100% do ganho possível, e o
erro caiu de 5,6 para 4,2 pontos. Sem caminhos para o nulo, o efeito de remoção vira a parte das jornadas vendidas que
passam pelo canal, e a ordem, que enganava o Markov, deixa de importar. Fica registrado como encontrado, e não como
recomendação.
