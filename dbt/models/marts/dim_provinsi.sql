-- Portal OJK masih pakai 34 provinsi. Empat provinsi baru hasil pemekaran Papua masih
-- digabung ke Papua dan Papua Barat.
-- Pakai alias, karena di BigQuery nama kolom yang sama dengan nama tabelnya dibaca sebagai satu baris utuh.
select s.kode as provinsi_id, s.provinsi, s.pulau, s.nama_ojk
from {{ ref('provinsi') }} as s
