-- Kredit dan NPL per bulan, dilihat dari lima sudut: total, ukuran usaha, provinsi, sektor,
-- dan kelompok bank. Rumusnya cuma ditulis sekali, jadi angkanya pasti konsisten.
{% set sudut = {
    'total': "'UMKM'",
    'ukuran': 'f.ukuran_usaha',
    'provinsi': 'f.provinsi_id',
    'sektor': 'f.sektor_id',
    'bank': 'f.kelompok_bank_id',
} %}
with diulang as (
    -- Tiap baris diulang sekali per sudut, biar bisa dijumlah bareng di bawah.
    {% for nama, kolom in sudut.items() %}
    select
        '{{ nama }}' as sudut,
        {{ kolom }} as kelompok,
        f.bulan,
        f.kualitas,
        f.bermasalah,
        f.nilai
    from {{ ref('fakta_kredit') }} as f
    {% if not loop.last %}union all{% endif %}
    {% endfor %}
),

gabungan as (
    select
        sudut,
        kelompok,
        bulan,
        sum(nilai) as kredit,
        sum(case when bermasalah then nilai else 0 end) as npl,
        sum(case when kualitas = 2 then nilai else 0 end) as perhatian_khusus
    from diulang
    group by sudut, kelompok, bulan
)

select
    g.sudut,
    g.kelompok,
    coalesce(p.provinsi, s.sektor, b.kelompok_bank, g.kelompok) as nama,
    g.bulan,
    g.kredit,
    g.npl,
    g.perhatian_khusus,
    100 * g.npl / nullif(g.kredit, 0) as persen_npl
from gabungan as g
left join {{ ref('dim_provinsi') }} as p on g.sudut = 'provinsi' and p.provinsi_id = g.kelompok
left join {{ ref('dim_sektor') }} as s on g.sudut = 'sektor' and s.sektor_id = g.kelompok
left join {{ ref('dim_kelompok_bank') }} as b on g.sudut = 'bank' and b.kelompok_bank_id = g.kelompok
