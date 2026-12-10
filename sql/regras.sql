-- Primeiro toque, último toque e linear: receita atribuída a cada canal.
-- Entradas registradas no DuckDB: toques(lead, ordem, canal) e vendas(lead, comprou, valor).
with jornada as (
    select
        t.canal,
        t.ordem,
        v.valor,
        count(*) over (partition by t.lead) as toques,
        max(t.ordem) over (partition by t.lead) as ultimo
    from toques t
    join vendas v using (lead)
    where v.comprou
)
select
    canal,
    sum(case when ordem = 0 then valor else 0 end) as primeiro_toque,
    sum(case when ordem = ultimo then valor else 0 end) as ultimo_toque,
    sum(valor / toques) as linear
from jornada
group by canal
order by canal
