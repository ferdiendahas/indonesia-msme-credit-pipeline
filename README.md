# Pantau Kredit UMKM

Pipeline data kredit UMKM di Indonesia: angka bulanan dari Portal Data OJK ditarik otomatis, diolah jadi
star schema, dicocokin lagi ke total OJK, lalu ditampilin per provinsi, sektor, dan kelompok bank.

**[Buka dashboard](https://ferdiendahas.github.io/indonesia-msme-credit-pipeline/)**, update otomatis tiap Senin.

![Dashboard Pantau Kredit UMKM](docs/dashboard.png)

## Temuan

Posisi Oktober 2026, total kredit UMKM Rp1.547 triliun:

- **Kredit bermasalah usaha mikro naik dari 2,4% ke 4,1%** sejak Januari 2023. Usaha menengah malah turun dari 5,9% ke 5,5%. Untuk semua UMKM sekarang 4,4%.
- **Bank daerah paling tinggi, 8,3%**, dibanding 3,9% di bank BUMN dan 4,4% di bank swasta.
- **Bank swasta ngurangin kredit UMKM.** Turun 11,8% dalam setahun, sementara bank BUMN naik 11,0%.
- **NPL selalu turun tiap Desember, lalu naik lagi di Januari.** Terjadi di 2023, 2024, dan 2025. Contohnya 4,50% di November 2025, 4,33% di Desember, lalu 4,60% di Januari.

## Alur data

```mermaid
flowchart LR
  A[Portal Data OJK] -->|Python + MDX| B[(PostgreSQL<br>schema mentah)]
  B -->|dbt| C[(Star schema<br>schema analitik)]
  C -->|dbt test| D[JSON ringkasan]
  D --> E[Dashboard React]
```

Airflow jalanin semuanya tiap Senin pagi. Kalau ada test yang gagal, prosesnya berhenti dan dashboard
tetap pakai data terakhir yang benar.

## Tabel

| Tabel | Isi |
|---|---|
| `fakta_kredit` | Sisa kredit di akhir bulan, per provinsi × sektor × ukuran usaha × kelompok bank × kualitas |
| `dim_provinsi` | 34 provinsi versi OJK, plus luar negeri dan yang nggak tercatat |
| `dim_sektor` | 21 sektor ekonomi |
| `dim_kelompok_bank` | Bank BUMN, bank daerah, bank swasta, cabang bank asing, dan yang nggak tercatat |
| `npl_bulanan` | Kredit dan NPL per bulan dari lima sudut |
| `perubahan_setahun` | Bulan terakhir dibanding bulan yang sama tahun lalu |

## Kenapa dibikin begini

- **Totalnya dicocokin dengan sumber.** Total per bulan ditanya terpisah ke OJK, lalu dibandingin dengan jumlah semua potongannya. Test ini yang nemuin masalah di bawah.
- **Kredit yang labelnya kosong ikut diambil.** Sampai September 2024 ada Rp3–6 triliun per bulan yang provinsinya nggak tercatat, dan di awal 2023 sekitar Rp0,7 triliun yang kelompok banknya juga kosong. Kubus OJK nggak nampilin baris itu kecuali ditanya khusus, jadi versi pertama script ini totalnya kurang sekitar 0,4%.
- **Pakai portal, bukan Excel Statistik Perbankan Indonesia.** Excel-nya nggak punya NPL UMKM per provinsi. Di edisi Juni 2025, tabel UMKM per provinsi (3.22.a) juga kelihatannya salah label: angka di baris Sumatera Selatan, Bangka Belitung, Kepulauan Riau, Gorontalo, dan Sulawesi Tenggara ketuker kalau dibandingin dengan portal.
- **Tiga bulan terakhir selalu ditarik ulang**, karena OJK kadang ngerevisi.
- **Dibandingin dengan bulan yang sama tahun lalu**, bukan bulan sebelumnya, karena NPL selalu turun tiap Desember.
- **Nilai kredit nggak boleh dijumlah antarbulan.** Ini posisi di akhir bulan, bukan transaksi.

## Jalanin di laptop

Butuh Python 3.12, Node.js 22, dan PostgreSQL yang lagi jalan.

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
./perbarui.sh                    # pertama kali sekitar 5 menit, selanjutnya kurang dari 1 menit
cd dashboard && npm install && npm run dev
```

Test: `python -m unittest discover tests`, `dbt build` di folder `dbt`, dan `npm test` di folder `dashboard`.

## Backup

Data mentahnya disimpan di beberapa tempat, jadi kalau satu hilang bisa dibangun lagi dari yang lain:

- **GitHub Releases** (backup utama): tiap Senin, setelah semua test lolos, semua file bulanan disimpan sebagai satu arsip. Satu Release per bulan data, yang lama nggak dihapus.
- **Laptop**: folder `data/mentah` dan PostgreSQL.
- **BigQuery**: salinan buat dipakai query, bukan backup.

Kalau OJK suatu saat ngebuang bulan lama dari portalnya, bulan itu tetap ada di sini. Mulihin data yang hilang:

```bash
python pulihin_data.py      # cuma ngisi file yang nggak ada
python muat_postgres.py
cd dbt && dbt build
```

## Salinan di BigQuery (opsional)

Model dan test dbt-nya sama persis, cuma target-nya yang beda.

```bash
pip install -r requirements-bigquery.txt
gcloud auth application-default login
export GCP_PROJECT=id-project-lu
python muat_bigquery.py
cd dbt && dbt build --target bigquery
```

PostgreSQL tetap yang utama, karena di BigQuery gratisan (sandbox) tabel kehapus setelah 60 hari.
Jalanin ulang dua perintah terakhir sebelum itu buat mundurin tanggalnya.

## Batasan

- Cuma kredit dari bank umum. BPR, pinjaman online, dan koperasi nggak termasuk.
- Datanya jumlah per kelompok, bukan per peminjam. Jadi bisa lihat di mana kredit bermasalahnya, tapi bukan penyebabnya.
- NPL bisa turun karena bank menghapus kredit macet dari pembukuan, bukan karena dibayar.
- Empat provinsi baru di Papua masih digabung ke Papua dan Papua Barat.
- Data mulai Januari 2023, dan bulan terbarunya telat sekitar dua bulan.
- Portalnya nggak punya API resmi. Script ini pakai jalur yang sama dengan tabel di situsnya, jadi bisa rusak kalau situsnya berubah.

## Sumber data

[Portal Data OJK, Kredit dan Pembiayaan UMKM](https://data.ojk.go.id/SJKPublic/Dataset/Dataset/Dataset/340), Otoritas Jasa Keuangan.
Proyek pribadi, nggak berafiliasi dengan OJK. Dikerjakan dengan bantuan AI (Claude).
