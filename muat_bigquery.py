"""Opsional: salin data mentah ke BigQuery, dataset "mentah".

Cara pakai:
    gcloud auth application-default login      # sekali aja
    export GCP_PROJECT=id-project-lu
    python muat_bigquery.py
    cd dbt && dbt build --target bigquery

Model dbt-nya sama persis dengan yang di PostgreSQL. Di BigQuery gratisan (sandbox),
tabel kehapus sendiri setelah 60 hari. Kalau itu kejadian, tinggal jalanin ulang.
"""

import csv
import gzip
import os
import tempfile

from google.cloud import bigquery

from muat_postgres import FOLDER_MENTAH, TABEL

LOKASI = os.environ.get("BQ_LOKASI", "asia-southeast2")   # Jakarta


def gabung(berkas, kolom, tujuan):
    """Semua file bulanan jadi satu, supaya tabelnya keganti sekaligus dalam satu proses."""
    n = 0
    with gzip.open(tujuan, "wt", newline="", encoding="utf-8") as keluar:
        w = csv.writer(keluar)
        for b in berkas:
            with gzip.open(b, "rt", newline="", encoding="utf-8") as f:
                baca = csv.reader(f)
                if next(baca) != kolom:
                    raise SystemExit(f"Kolom {b.name} beda dari yang diharapkan")
                for baris in baca:
                    w.writerow(baris)
                    n += 1
    tujuan.seek(0)
    return n


def muat(klien, nama, berkas):
    kolom = TABEL[nama]
    aturan = bigquery.LoadJobConfig(
        schema=[bigquery.SchemaField(k, "STRING") for k in kolom],   # sama kayak PostgreSQL: teks dulu
        source_format="CSV",
        write_disposition="WRITE_TRUNCATE",
    )
    with tempfile.TemporaryFile() as sementara:
        n = gabung(berkas, kolom, sementara)
        kerja = klien.load_table_from_file(sementara, f"{klien.project}.mentah.{nama}", job_config=aturan)
        kerja.result()
    if kerja.output_rows != n:
        raise SystemExit(f"mentah.{nama}: dikirim {n:,} baris, tapi yang masuk {kerja.output_rows:,}")
    print(f"BigQuery mentah.{nama}: {n:,} baris")


def main():
    proyek = os.environ.get("GCP_PROJECT") or exit("Isi dulu GCP_PROJECT dengan id project Google Cloud lu")
    bulanan = sorted(FOLDER_MENTAH.glob("kredit_*.csv.gz"))
    total = FOLDER_MENTAH / "total.csv.gz"
    if not bulanan or not total.exists():
        raise SystemExit("Datanya belum lengkap. Jalanin ambil_data.py dulu.")
    klien = bigquery.Client(project=proyek, location=LOKASI)
    klien.create_dataset("mentah", exists_ok=True)
    muat(klien, "kredit", bulanan)
    muat(klien, "total", [total])


if __name__ == "__main__":
    main()
