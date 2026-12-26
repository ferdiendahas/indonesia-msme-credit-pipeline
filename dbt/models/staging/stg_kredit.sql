-- Label OJK bentuknya "007.Perdagangan Besar..." atau "005. Macet".
-- Yang dipakai cuma nomornya, karena tulisannya bisa berubah.
select
    cast({{ dbt.concat(["bulan", "'-01'"]) }} as date) as bulan,
    trim(provinsi) as provinsi_ojk,
    substr(sektor, 1, 3) as sektor_id,
    case substr(ukuran_usaha, 1, 3)
        when '001' then 'Kecil'
        when '002' then 'Menengah'
        when '003' then 'Mikro'
    end as ukuran_usaha,
    -- 1 lancar, 2 dalam perhatian khusus, 3 kurang lancar, 4 diragukan, 5 macet
    cast(substr(kualitas, 1, 3) as {{ dbt.type_int() }}) as kualitas,
    substr(kelompok_bank, 1, 1) as kelompok_bank_id,
    cast(nilai as numeric) as nilai
from {{ source('mentah', 'kredit') }}
