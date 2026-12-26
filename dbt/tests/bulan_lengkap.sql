-- Nggak boleh ada bulan yang bolong di tengah.
with urutan as (
    select bulan, lag(bulan) over (order by bulan) as sebelumnya
    from (select distinct bulan from {{ ref('fakta_kredit') }}) as b
)
select bulan, sebelumnya
from urutan
where sebelumnya is not null and cast({{ dbt.dateadd('month', 1, 'sebelumnya') }} as date) <> bulan
