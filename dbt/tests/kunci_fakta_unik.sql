-- Satu kombinasi cuma boleh muncul sekali. Kalau dobel, totalnya kegedean.
select bulan, provinsi_id, sektor_id, kelompok_bank_id, ukuran_usaha, kualitas, count(*) as n
from {{ ref('fakta_kredit') }}
group by 1, 2, 3, 4, 5, 6
having count(*) > 1
