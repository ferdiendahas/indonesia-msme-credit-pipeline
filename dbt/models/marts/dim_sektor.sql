select kode as sektor_id, sektor
from {{ ref('sektor') }}
