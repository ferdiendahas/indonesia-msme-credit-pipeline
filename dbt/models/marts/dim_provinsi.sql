-- Portal OJK masih pakai 34 provinsi. Empat provinsi baru hasil pemekaran Papua masih
-- digabung ke Papua dan Papua Barat.
select kode as provinsi_id, provinsi, pulau, nama_ojk
from {{ ref('provinsi') }}
