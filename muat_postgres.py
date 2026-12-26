"""Langkah 2: masukin semua file bulanan ke PostgreSQL, schema "mentah".

Cara pakai:
    python muat_postgres.py

Semua kolom disimpan sebagai TEXT dulu. Ubah tipe dan bersih-bersih urusan dbt.
"""

import csv
import gzip
import os
from pathlib import Path

import psycopg
from psycopg import sql

FOLDER_MENTAH = Path(os.environ.get("FOLDER_MENTAH", Path(__file__).parent / "data" / "mentah"))
NAMA_DB = os.environ.get("NAMA_DB", "kredit_umkm_id")
TABEL = {
    "kredit": ["bulan", "provinsi", "sektor", "ukuran_usaha", "kualitas", "kelompok_bank", "nilai"],
    "total": ["bulan", "nilai"],
}


def siapin_database():
    with psycopg.connect("dbname=postgres host=localhost", autocommit=True) as kon:
        if not kon.execute("SELECT 1 FROM pg_database WHERE datname = %s", [NAMA_DB]).fetchone():
            kon.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(NAMA_DB)))
            print(f"Database {NAMA_DB} dibikin")


def muat(kon, nama, kolom, berkas):
    """Tabel dikosongin lalu diisi ulang dalam satu transaksi, jadi aman diulang."""
    tabel = sql.Identifier("mentah", nama)
    isi = sql.SQL(", ").join(sql.SQL("{} text").format(sql.Identifier(k)) for k in kolom)
    kon.execute(sql.SQL("CREATE TABLE IF NOT EXISTS {} ({})").format(tabel, isi))
    kon.execute(sql.SQL("TRUNCATE {}").format(tabel))
    n = 0
    with kon.cursor().copy(sql.SQL("COPY {} FROM STDIN").format(tabel)) as salin:
        for b in berkas:
            with gzip.open(b, "rt", newline="", encoding="utf-8") as f:
                baca = csv.reader(f)
                if next(baca) != kolom:
                    raise SystemExit(f"Kolom {b.name} beda dari yang diharapkan")
                for baris in baca:
                    salin.write_row(baris)
                    n += 1
    kon.execute(sql.SQL("ANALYZE {}").format(tabel))
    print(f"mentah.{nama}: {n:,} baris dari {len(berkas)} file")


def main():
    bulanan = sorted(FOLDER_MENTAH.glob("kredit_*.csv.gz"))
    if not bulanan or not (FOLDER_MENTAH / "total.csv.gz").exists():
        raise SystemExit("Datanya belum lengkap. Jalanin ambil_data.py dulu.")
    siapin_database()
    with psycopg.connect(f"dbname={NAMA_DB} host=localhost") as kon:
        kon.execute("CREATE SCHEMA IF NOT EXISTS mentah")
        muat(kon, "kredit", TABEL["kredit"], bulanan)
        muat(kon, "total", TABEL["total"], [FOLDER_MENTAH / "total.csv.gz"])


if __name__ == "__main__":
    main()
