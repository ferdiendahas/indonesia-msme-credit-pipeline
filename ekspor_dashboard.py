"""Langkah 4: ubah tabel analisis jadi satu file JSON kecil buat dashboard.

Cara pakai:
    python ekspor_dashboard.py
"""

import json
import os
from datetime import date
from decimal import Decimal
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

NAMA_DB = os.environ.get("NAMA_DB", "kredit_umkm_id")
TUJUAN = Path(__file__).parent / "dashboard" / "public" / "data" / "ringkasan.json"

BULANAN = """
    SELECT sudut, kelompok AS kode, bulan, round(kredit) AS kredit, round(npl) AS npl, round(persen_npl, 3) AS persen
    FROM analitik.npl_bulanan ORDER BY sudut, kelompok, bulan
"""
SETAHUN = """
    SELECT sudut, kelompok AS kode, nama, round(kredit) AS kredit, round(npl) AS npl, round(persen_npl, 3) AS persen,
           round(persen_npl_lalu, 3) AS persen_lalu, round(npl_lalu) AS npl_lalu, round(perhatian_khusus) AS perhatian_khusus,
           round(pertumbuhan_kredit, 2) AS pertumbuhan
    FROM analitik.perubahan_setahun ORDER BY persen_npl DESC
"""


def main():
    hasil = {"bulan": [], "deret": {}, "terakhir": {}}
    with psycopg.connect(f"dbname={NAMA_DB} host=localhost", row_factory=dict_row) as kon:
        hasil["bulan"] = [b["bulan"] for b in kon.execute("SELECT DISTINCT bulan FROM analitik.npl_bulanan ORDER BY 1")]
        # Disimpan sebagai deret angka per kelompok, urut bulan, biar filenya kecil.
        posisi = {b: i for i, b in enumerate(hasil["bulan"])}
        for b in kon.execute(BULANAN):
            d = hasil["deret"].setdefault(b["sudut"], {}).setdefault(
                b["kode"], {"kredit": [None] * len(posisi), "persen": [None] * len(posisi)})
            d["kredit"][posisi[b["bulan"]]] = b["kredit"]
            d["persen"][posisi[b["bulan"]]] = b["persen"]
        for b in kon.execute(SETAHUN):
            hasil["terakhir"].setdefault(b.pop("sudut"), []).append(b)

    def ke_json(n):
        if isinstance(n, Decimal):
            return int(n) if n == n.to_integral_value() else float(n)
        if isinstance(n, date):
            return n.strftime("%Y-%m")
        raise TypeError(type(n))

    TUJUAN.parent.mkdir(parents=True, exist_ok=True)
    TUJUAN.write_text(json.dumps(hasil, default=ke_json, separators=(",", ":")))
    print(f"Tersimpan: {TUJUAN.name}, {TUJUAN.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
