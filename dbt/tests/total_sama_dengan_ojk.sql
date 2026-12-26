-- Pencocokan: jumlah semua potongan harus sama dengan total yang ditanya terpisah ke OJK.
-- Kalau ada halaman yang kepotong atau provinsi yang hilang, ketahuan di sini.
-- Selisih sampai Rp1 juta dimaklumi, itu cuma pembulatan dari angka di atas Rp1.000 triliun.
with hasil as (
    select bulan, sum(nilai) as nilai from {{ ref('fakta_kredit') }} group by bulan
),
ojk as (
    select cast({{ dbt.concat(["bulan", "'-01'"]) }} as date) as bulan, cast(nilai as numeric) as nilai
    from {{ source('mentah', 'total') }}
)
select ojk.bulan as bulan_ojk, hasil.bulan as bulan_hasil, ojk.nilai as nilai_ojk, hasil.nilai as nilai_hasil
from ojk
full outer join hasil on hasil.bulan = ojk.bulan
where ojk.bulan is null or hasil.bulan is null or abs(ojk.nilai - hasil.nilai) > 1000000
