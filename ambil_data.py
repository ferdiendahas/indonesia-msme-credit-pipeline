"""Langkah 1: ambil data kredit UMKM per bulan dari Portal Data OJK.

Cara pakai:
    python ambil_data.py          # bulan yang belum ada, plus 3 bulan terakhir
    python ambil_data.py --semua  # ulang semua bulan

Portal OJK nyimpen datanya di "kubus" (OLAP): satu angka kredit yang bisa dipecah menurut
provinsi, sektor, ukuran usaha, kelompok bank, dan kualitas kredit. Tabel di situsnya nanya
ke kubus itu pakai bahasa MDX. Script ini ngirim pertanyaan yang sama, satu bulan sekali.
"""

import csv
import gzip
import os
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from xml.sax.saxutils import escape

ALAMAT = "https://data.ojk.go.id/SJKPublic/datasource/"
FOLDER_MENTAH = Path(os.environ.get("FOLDER_MENTAH", Path(__file__).parent / "data" / "mentah"))
KUBUS = "[BU_KreditdanPembiayaanEntitas]"
NILAI = "[Measures].[Kredit dan Pembiayaan Entitas]"
# Pinjaman ke bank lain nggak dihitung, sama kayak di Statistik Perbankan Indonesia.
BUKAN_BANK = "[Golongan Debitur].[Golongan Debitur].&[002.Bukan Bank]"
UMKM = "{" + ",".join(
    f"[Kategori UMKM].[Jenis Usaha].&[{j}]" for j in ("001. Usaha Kecil", "002. Usaha Menengah", "003. Usaha Mikro")
) + "}"
KOLOM = ["bulan", "provinsi", "sektor", "ukuran_usaha", "kualitas", "kelompok_bank", "nilai"]
BULAN_DIULANG = 3   # OJK kadang ngerevisi bulan-bulan terakhir


def anggota(dimensi):
    """Semua isi satu dimensi, TERMASUK yang kosong ("Unknown").

    Sebagian kredit lama nggak ada provinsi atau kelompok banknya, dan kubus OJK nggak ngasih tahu
    kecuali ditanya khusus. Tanpa UnknownMember, totalnya kurang Rp3-6 triliun sampai September 2024.
    """
    d = f"[{dimensi}].[{dimensi}]"
    return f"{{{d}.[{dimensi}].Members, {d}.UnknownMember}}"


def tanya(mdx):
    """Kirim satu MDX. Hasil: (label baris, label kolom, {nomor sel: nilai})."""
    badan = (
        '<Envelope xmlns="http://schemas.xmlsoap.org/soap/envelope/"><Body>'
        '<Execute xmlns="urn:schemas-microsoft-com:xml-analysis">'
        f"<Command><Statement>{escape(mdx)}</Statement></Command>"
        "<Properties><PropertyList><Catalog>PORTALSJKCUBE_BU</Catalog>"
        "<Format>Multidimensional</Format><AxisFormat>TupleFormat</AxisFormat><Content>Data</Content>"
        "</PropertyList></Properties></Execute></Body></Envelope>"
    ).encode()
    permintaan = urllib.request.Request(ALAMAT, data=badan, headers={
        "Content-Type": "text/xml", "User-Agent": "Mozilla/5.0 (proyek belajar)"})
    for percobaan in range(1, 4):
        try:
            with urllib.request.urlopen(permintaan, timeout=120) as r:
                return baca_jawaban(r.read())
        except (OSError, ET.ParseError) as e:   # koneksi putus, atau jawabannya kepotong
            print(f"  percobaan {percobaan} gagal: {e}")
            time.sleep(10 * percobaan)
    sys.exit("Portal OJK nggak bisa dihubungi")


def baca_jawaban(xml):
    akar = ET.fromstring(xml)
    salah = akar.find(".//{*}faultstring")
    if salah is None:
        salah = akar.find(".//{*}Error")
    if salah is not None:
        sys.exit(f"Portal OJK nolak pertanyaannya: {salah.text or salah.get('Description')}")
    sumbu = [
        [tuple(m.findtext("{*}Caption") for m in t.findall("{*}Member")) for t in s.iter() if t.tag.endswith("}Tuple")]
        for s in akar.findall(".//{*}Axes/{*}Axis") if s.get("name") != "SlicerAxis"
    ]
    # Nilainya disimpan sebagai teks biar nggak ada pembulatan.
    sel = {int(c.get("CellOrdinal")): c.findtext("{*}Value") for c in akar.findall(".//{*}CellData/{*}Cell")}
    return sumbu[1], sumbu[0], {k: v for k, v in sel.items() if v is not None}


def cari_total():
    """Total kredit UMKM tiap bulan, langsung dari OJK. Dipakai dbt buat ngecek hasil tarikan."""
    baris, _, sel = tanya(
        f"SELECT {{{NILAI}}} ON 0, NON EMPTY [Bulan].[Bulan].[Bulan].Members ON 1 FROM "
        f"(SELECT {UMKM} ON 0 FROM {KUBUS}) WHERE ({BUKAN_BANK})")
    return {b[0]: sel[i] for i, b in enumerate(baris) if i in sel}


def total_tersimpan():
    berkas = FOLDER_MENTAH / "total.csv.gz"
    if not berkas.exists():
        return {}
    with gzip.open(berkas, "rt", newline="", encoding="utf-8") as f:
        return {b["bulan"]: b["nilai"] for b in csv.DictReader(f)}


def ambil_bulan(bulan):
    if not re.fullmatch(r"\d{4}-\d{2}", bulan):
        sys.exit(f"Bulan aneh dari portal: {bulan!r}")
    baris, kolom, sel = tanya(
        f"SELECT NON EMPTY {UMKM}*{anggota('Kualitas Kredit')}*{anggota('Kelompok Bank')} ON 0, "
        f"NON EMPTY {anggota('DATI1')}*{anggota('Sektor Ekonomi')} ON 1 FROM {KUBUS} "
        f"WHERE ([Bulan].[Bulan].&[{bulan}],{BUKAN_BANK},{NILAI}) CELL PROPERTIES VALUE")
    # Nomor sel ngitung ke kanan dulu, baru turun.
    hasil = [(bulan, *baris[n // len(kolom)], *kolom[n % len(kolom)], v) for n, v in sorted(sel.items())]
    simpan(FOLDER_MENTAH / f"kredit_{bulan}.csv.gz", KOLOM, hasil)
    print(f"{bulan}: {len(hasil):,} baris")


def simpan(tujuan, kepala, baris):
    """Tulis ke .sementara dulu, jadi proses yang mati di tengah nggak ninggalin file setengah."""
    sementara = tujuan.with_suffix(".sementara")
    with gzip.open(sementara, "wt", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(kepala)
        w.writerows(baris)
    sementara.rename(tujuan)


def main():
    FOLDER_MENTAH.mkdir(parents=True, exist_ok=True)
    total = cari_total()
    semua = sorted(total)
    if not semua:
        sys.exit("Portal OJK nggak ngasih satu bulan pun")
    perlu = [b for b in semua if "--semua" in sys.argv or b in semua[-BULAN_DIULANG:]
             or not (FOLDER_MENTAH / f"kredit_{b}.csv.gz").exists()]
    print(f"Portal punya {len(semua)} bulan ({semua[0]} sampai {semua[-1]}), ambil {len(perlu)}")
    # Cuma dua permintaan barengan, biar nggak ngebebanin server OJK.
    with ThreadPoolExecutor(2) as kolam:
        list(kolam.map(ambil_bulan, perlu))
    # Totalnya ditulis terakhir, jadi selalu cocok dengan file yang udah lengkap.
    # Kalau suatu saat OJK ngebuang bulan lama, file dan total yang udah kita punya tetap dipakai.
    simpan(FOLDER_MENTAH / "total.csv.gz", ["bulan", "nilai"], sorted({**total_tersimpan(), **total}.items()))


if __name__ == "__main__":
    main()
