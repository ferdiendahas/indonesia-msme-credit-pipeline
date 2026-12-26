-- Cuma peringatan: sisa kredit harusnya nggak minus.
{{ config(severity='warn') }}
select * from {{ ref('fakta_kredit') }} where nilai < 0
