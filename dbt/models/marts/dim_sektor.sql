select s.kode as sektor_id, s.sektor   -- alias, alasannya sama kayak di dim_provinsi
from {{ ref('sektor') }} as s
