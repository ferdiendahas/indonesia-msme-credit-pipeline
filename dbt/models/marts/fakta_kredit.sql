-- Satu baris = sisa kredit UMKM (baki debet) di akhir bulan, untuk satu kombinasi
-- provinsi, sektor, ukuran usaha, kelompok bank, dan kualitas kredit.
--
-- Ini angka POSISI, bukan transaksi. Boleh dijumlah antarprovinsi, tapi JANGAN antarbulan:
-- kredit yang sama bakal kehitung berkali-kali.
select
    s.bulan,
    p.provinsi_id,
    s.sektor_id,
    s.kelompok_bank_id,
    s.ukuran_usaha,
    s.kualitas,
    s.kualitas >= 3 as bermasalah,   -- definisi NPL: kurang lancar, diragukan, macet
    s.nilai
from {{ ref('stg_kredit') }} as s
left join {{ ref('dim_provinsi') }} as p on p.nama_ojk = s.provinsi_ojk
