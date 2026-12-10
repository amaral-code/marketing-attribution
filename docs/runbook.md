# Runbook: rodar a atribuição com jornadas reais

Para quando a NovaTech tiver as jornadas de verdade (UTMs, eventos e e-mails ligados ao lead no CRM).

## Entrada

Duas tabelas, no mesmo formato de `atribuicao/dados.py`:

- **`toques(lead, ordem, canal)`**: um toque por linha, com `ordem = 0` no primeiro;
- **`vendas(lead, comprou, valor)`**: **todos** os leads, inclusive os que não compraram.

## Checagens antes de rodar (os testes já fazem as 2 primeiras)

| Checagem | Se falhar |
| --- | --- |
| As 3 regras em SQL somam a receita vendida | há toque sem lead ou lead duplicado |
| O primeiro toque bate com o canal de origem do lead | a ordem dos toques está errada (fuso, empate de horário) |
| Mais de 80% dos leads têm jornada guardada | rastreio quebrado: as participações refletem quem é rastreado, não o canal |
| O canal "direto/desconhecido" fica abaixo de 15% dos toques | a atribuição sobra para um canal que não dá para comprar |

## Rodar

```bash
python -m atribuicao.experimento   # cerca de 4 min nos 3 cenários
python -m atribuicao.graficos      # imagens/ e painel/atribuicao.csv
```

## Ler o resultado

- **Não decidir pelo último toque.** Aqui ele trouxe 48% do ganho possível.
- **Ver se os modelos concordam no corte.** Aqui 4 de 5 mandaram cortar metade do evento. Quando concordam, a decisão é robusta. Quando discordam (Google Ads: de +R$ 38 mil a +R$ 189 mil), **testar antes de mover**: desligar o canal numa região ou semana sorteada e medir, como no [projeto 13](https://github.com/amaral-code/ab-testing-campaigns).
- **Nenhum modelo de atribuição mede efeito causal.** Eles só acertaram aqui porque a verdade plantada se parece com o que medem.
