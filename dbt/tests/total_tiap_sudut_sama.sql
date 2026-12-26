-- Total dari sudut provinsi, sektor, ukuran, dan bank harus sama semua.
select bulan
from (
    select bulan, sudut, sum(kredit) as kredit, sum(npl) as npl
    from {{ ref('npl_bulanan') }}
    group by bulan, sudut
) as t
group by bulan
having max(kredit) <> min(kredit) or max(npl) <> min(npl)
