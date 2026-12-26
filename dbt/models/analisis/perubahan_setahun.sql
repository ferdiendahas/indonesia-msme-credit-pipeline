-- Bulan terakhir dibanding bulan yang sama tahun lalu.
-- Dibandingin setahun, bukan sebulan, karena NPL biasanya turun tiap Desember
-- waktu bank beres-beres pembukuan.
with terakhir as (
    select max(bulan) as bulan from {{ ref('npl_bulanan') }}
)

select
    i.sudut,
    i.kelompok,
    i.nama,
    i.bulan,
    i.kredit,
    i.npl,
    i.persen_npl,
    i.perhatian_khusus,
    l.kredit as kredit_lalu,
    l.npl as npl_lalu,
    l.persen_npl as persen_npl_lalu,
    i.persen_npl - l.persen_npl as selisih_poin,
    100 * (i.kredit / nullif(l.kredit, 0) - 1) as pertumbuhan_kredit
from {{ ref('npl_bulanan') }} as i
join terakhir as t on t.bulan = i.bulan
left join {{ ref('npl_bulanan') }} as l
    on l.sudut = i.sudut
    and l.kelompok = i.kelompok
    and l.bulan = cast({{ dbt.dateadd('year', -1, 'i.bulan') }} as date)
