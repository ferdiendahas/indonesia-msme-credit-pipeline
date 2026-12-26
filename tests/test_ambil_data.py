"""Test tanpa internet: jawaban OJK-nya dibikin sendiri."""

import csv
import gzip
import io
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import ambil_data
import pulihin_data

NS = 'xmlns="urn:schemas-microsoft-com:xml-analysis:mddataset"'


def sumbu(nama, tuples):
    isi = "".join("<Tuple>" + "".join(f"<Member><Caption>{m}</Caption></Member>" for m in t) + "</Tuple>" for t in tuples)
    return f'<Axis name="{nama}"><Tuples>{isi}</Tuples></Axis>'


def jawaban(kolom, baris, sel):
    isi = "".join(f'<Cell CellOrdinal="{n}"><Value>{v}</Value></Cell>' for n, v in sel.items())
    return (f"<root {NS}><Axes>{sumbu('Axis0', kolom)}{sumbu('Axis1', baris)}{sumbu('SlicerAxis', [('x',)])}</Axes>"
            f"<CellData>{isi}</CellData></root>").encode()


class TestAmbil(unittest.TestCase):
    def test_nomor_sel_dipasangin_ke_label_yang_benar(self):
        kolom = [("001. Usaha Kecil", "001. Lancar", "2. BPD"), ("003. Usaha Mikro", "005. Macet", "1. Bank Persero")]
        baris = [("Aceh", "001.Pertanian"), ("Bali", "007.Perdagangan")]
        hasil = ambil_data.baca_jawaban(jawaban(kolom, baris, {0: "10", 3: "1.2345E11"}))
        with tempfile.TemporaryDirectory() as f, mock.patch.object(ambil_data, "FOLDER_MENTAH", Path(f)), \
                mock.patch.object(ambil_data, "tanya", return_value=hasil):
            ambil_data.ambil_bulan("2026-10")
            with gzip.open(Path(f) / "kredit_2026-10.csv.gz", "rt") as b:
                isi = list(csv.reader(b))
        self.assertEqual(isi[1:], [
            ["2026-10", "Aceh", "001.Pertanian", "001. Usaha Kecil", "001. Lancar", "2. BPD", "10"],
            ["2026-10", "Bali", "007.Perdagangan", "003. Usaha Mikro", "005. Macet", "1. Bank Persero", "1.2345E11"],
        ])

    def test_pesan_error_dari_ojk_bikin_berhenti(self):
        xml = b"<Envelope><Body><Fault><faultstring>MDX salah</faultstring></Fault></Body></Envelope>"
        with self.assertRaisesRegex(SystemExit, "MDX salah"):
            ambil_data.baca_jawaban(xml)

    def test_cuma_ambil_yang_belum_ada_dan_tiga_bulan_terakhir(self):
        total = {f"2026-{b:02d}": "1" for b in range(1, 7)}
        with tempfile.TemporaryDirectory() as f, mock.patch.object(ambil_data, "FOLDER_MENTAH", Path(f)), \
                mock.patch.object(ambil_data, "cari_total", return_value=total), \
                mock.patch.object(ambil_data.sys, "argv", ["ambil_data.py"]), \
                mock.patch.object(ambil_data, "ambil_bulan") as ambil:
            for b in ("2026-01", "2026-03", "2026-05"):
                (Path(f) / f"kredit_{b}.csv.gz").touch()
            ambil_data.main()
        self.assertEqual(sorted(p.args[0] for p in ambil.call_args_list), ["2026-02", "2026-04", "2026-05", "2026-06"])

    def test_bulan_yang_dibuang_ojk_nggak_ikut_hilang(self):
        with tempfile.TemporaryDirectory() as f, mock.patch.object(ambil_data, "FOLDER_MENTAH", Path(f)), \
                mock.patch.object(ambil_data.sys, "argv", ["ambil_data.py"]), \
                mock.patch.object(ambil_data, "ambil_bulan"):
            for jawaban_ojk in ({"2023-01": "5", "2023-02": "6"}, {"2023-02": "7", "2023-03": "8"}):
                with mock.patch.object(ambil_data, "cari_total", return_value=jawaban_ojk):
                    ambil_data.main()
            self.assertEqual(ambil_data.total_tersimpan(), {"2023-01": "5", "2023-02": "7", "2023-03": "8"})


class TestPulihin(unittest.TestCase):
    def test_cuma_ngisi_file_yang_hilang(self):
        with tempfile.TemporaryDirectory() as f, mock.patch.object(pulihin_data, "FOLDER_MENTAH", Path(f) / "mentah"):
            isi = io.BytesIO()
            with tarfile.open(fileobj=isi, mode="w:gz") as t:
                for nama in ("kredit_2023-01.csv.gz", "kredit_2023-02.csv.gz", "../jahat.csv.gz"):
                    info = tarfile.TarInfo(nama)
                    info.size = 6
                    t.addfile(info, io.BytesIO(b"backup"))
            (Path(f) / "mentah").mkdir()
            (Path(f) / "mentah" / "kredit_2023-01.csv.gz").write_bytes(b"baru")
            self.assertEqual(pulihin_data.pulihin(isi.getvalue()), ["kredit_2023-02.csv.gz"])
            self.assertEqual((Path(f) / "mentah" / "kredit_2023-01.csv.gz").read_bytes(), b"baru")
            self.assertFalse((Path(f) / "jahat.csv.gz").exists())


if __name__ == "__main__":
    unittest.main()
