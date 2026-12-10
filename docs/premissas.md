# Premissas das jornadas e do efeito de cada canal

Fixadas antes de rodar os modelos. **O efeito dos canais é posto por mim.**

## Jornada de cada lead (a partir dos campos reais do gerador)

| Toque | Quantos | Quando |
| --- | --- | --- |
| Canal de origem (`channel`) | 1 | sempre o primeiro |
| E-mail | `email_opens` | espalhados na jornada |
| Orgânico (visita ao site) | `page_views` ÷ 3, para cima | espalhados |
| Webinar | 1 se `attended_webinar` | no meio |
| LinkedIn Ads | Poisson(0,4) | na primeira metade |
| Evento | 1 com chance de 8% | no meio |
| **Google Ads (busca pela marca)** | Poisson(0,5), **mais 1 se pediu demo** | **no fim**: quem já decidiu busca a marca e clica no anúncio |

Indicação só aparece como origem.

## Chance de venda (logística)

`logit(p) = b0 + 1,0 × pediu_demo + porte + cargo + Σ β_canal × log(1 + toques do canal)`

| Canal | β verdadeiro | O que a premissa representa |
| --- | ---: | --- |
| Indicação | 1,2 | quem chega indicado compra muito mais |
| Evento | 0,9 | caro e raro, mas forte |
| Webinar | 0,8 | forte |
| Orgânico | 0,25 | médio |
| LinkedIn Ads | 0,20 | fraco |
| E-mail | 0,15 | fraco por toque, mas frequente |
| **Google Ads** | **0,05** | **quase nada:** captura quem já ia comprar (a demo é que vende) |

- `b0` é calibrado para a taxa de venda dar 7,0%, como no gerador.
- Porte: 51-200 e 201-1000 levam +0,3; 1-10 leva −0,3.
- Cargo: diretor e c-level levam +0,2.
- O valor de cada venda é sorteado das 562 vendas reais (média de R$ 26.144).

**A armadilha plantada:** o Google Ads está quase sempre no fim da jornada de quem pediu demo, e quem pediu demo compra muito mais. Um modelo que olha a ordem ou a coocorrência tende a dar crédito ao Google Ads pelo que a demo fez.
