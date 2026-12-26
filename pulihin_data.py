"""Balikin data mentah dari backup di GitHub Releases.

Cara pakai:
    python pulihin_data.py

Cuma ngisi file yang hilang. File yang masih ada di laptop nggak ditimpa.
"""

import io
import os
import re
import tarfile
import urllib.error
import urllib.request

from ambil_data import FOLDER_MENTAH

REPO = os.environ.get("GITHUB_REPOSITORY", "ferdiendahas/indonesia-msme-credit-pipeline")
ALAMAT = f"https://github.com/{REPO}/releases/latest/download/data-mentah.tar.gz"
NAMA_WAJAR = re.compile(r"(kredit_\d{4}-\d{2}|total)\.csv\.gz")


def pulihin(arsip):
    FOLDER_MENTAH.mkdir(parents=True, exist_ok=True)
    balik = []
    with tarfile.open(fileobj=io.BytesIO(arsip), mode="r:gz") as t:
        for isi in t:
            tujuan = FOLDER_MENTAH / isi.name
            if isi.isfile() and NAMA_WAJAR.fullmatch(isi.name) and not tujuan.exists():
                tujuan.write_bytes(t.extractfile(isi).read())
                balik.append(isi.name)
    return balik


def main():
    try:
        with urllib.request.urlopen(ALAMAT, timeout=120) as r:
            arsip = r.read()
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        print("Belum ada backup di GitHub")   # normal waktu pertama kali jalan
        return
    print(f"{len(pulihin(arsip))} file dibalikin dari backup")


if __name__ == "__main__":
    main()
