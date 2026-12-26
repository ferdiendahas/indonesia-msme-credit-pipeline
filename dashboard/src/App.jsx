import { useEffect, useState } from "react";
import { Kolom, Peta, Sektor, SeribuKotak } from "./Grafik.jsx";
import { POSISI, judulUtama, namaBulan, persen, rupiah, selisih, sorotan } from "./format.js";

// Kelompok yang kreditnya kecil, persennya gampang lompat. Cuma ditaruh di tabel.
const MINIMAL_KREDIT = 1e12;
const UKURAN = ["Mikro", "Kecil", "Menengah"];

function Tabel({ kepala, data }) {
  return (
    <details>
      <summary>Lihat semua angkanya</summary>
      <div className="tinggi">
        <table className="data">
          <thead><tr>{[kepala, "Kredit", "Bermasalah", "Persen", "Setahun lalu"].map((k) => <th key={k}>{k}</th>)}</tr></thead>
          <tbody>
            {data.map((d) => (
              <tr key={d.kode}><td>{d.nama}</td><td>{rupiah(d.kredit)}</td><td>{rupiah(d.npl)}</td><td>{persen(d.persen, 2)}</td><td>{persen(d.persen_lalu, 2)}</td></tr>
            ))}
          </tbody>
        </table>
      </div>
    </details>
  );
}

export default function App() {
  const [data, setData] = useState(null);
  const [gagal, setGagal] = useState(false);
  const [pilihan, setPilihan] = useState(null);

  useEffect(() => {
    fetch("./data/ringkasan.json")
      .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then(setData)
      .catch(() => setGagal(true));
  }, []);

  if (gagal) return <main className="pita"><p>Datanya gagal dimuat. Coba muat ulang halaman ini.</p></main>;
  if (!data) return <main className="pita"><p>Memuat data…</p></main>;

  const { bulan, deret, terakhir } = data;
  const total = terakhir.total[0];
  const nasional = deret.total.UMKM.persen;
  const s = sorotan(deret.ukuran);
  const ukuran = pilihan ?? s.nama;
  const nilai = ukuran === "Semua" ? nasional : deret.ukuran[ukuran].persen;
  const skala = Math.max(...UKURAN.flatMap((u) => deret.ukuran[u].persen));
  const cukup = (d) => d.filter((k) => k.kredit >= MINIMAL_KREDIT);
  const sektor = cukup(terakhir.sektor);
  const bank = cukup(terakhir.bank);
  const provinsi = terakhir.provinsi.filter((p) => POSISI[p.kode]);
  const kini = namaBulan(bulan.at(-1));

  return (
    <>
      <header className="pita pembuka">
        <div className="atas">
          <span>Pantau Kredit UMKM</span>
          <nav aria-label="Bagian halaman"><a href="#provinsi">Provinsi</a><a href="#sektor">Sektor</a><a href="#bank">Bank</a></nav>
        </div>
        <div>
          <h1>{judulUtama(s)}</h1>
          <p className="lead">
            Itu perubahan dari {namaBulan(bulan[0])} sampai {kini}. Untuk semua kredit UMKM di Indonesia, yang bermasalah sekarang{" "}
            {persen(total.persen)}, {selisih(total.persen, total.persen_lalu)} dari setahun lalu.
          </p>
        </div>
        <div className="pilih-umur">
          <span>Persen kredit bermasalah per bulan, {ukuran === "Semua" ? "semua UMKM" : `usaha ${ukuran.toLowerCase()}`}</span>
          <div className="tombol" role="group" aria-label="Pilih ukuran usaha">
            {[...UKURAN, "Semua"].map((u) => (
              <button key={u} type="button" aria-pressed={u === ukuran} onClick={() => setPilihan(u)}>{u}</button>
            ))}
          </div>
        </div>
        <Kolom bulan={bulan} nilai={nilai} skala={skala} />
      </header>

      <section className="pita angka-utama" aria-label="Angka utama">
        <dl>
          {[
            ["Kredit UMKM", rupiah(total.kredit), `${total.pertumbuhan < 0 ? "turun" : "naik"} ${persen(Math.abs(total.pertumbuhan))} setahun`],
            ["Bermasalah", rupiah(total.npl), `${persen(total.persen, 2)} dari semua kredit`],
            ["Mulai nunggak", rupiah(total.perhatian_khusus), "telat bayar sampai 90 hari"],
            ["Setahun lalu", persen(total.persen_lalu, 2), "kredit yang bermasalah"],
          ].map(([judul, isi, catatan]) => <div key={judul}><dt>{judul}</dt><dd>{isi}</dd><dd>{catatan}</dd></div>)}
        </dl>
      </section>

      <main>
        <section className="pita" id="provinsi">
          <h2>{provinsi[0].nama} paling tinggi, {provinsi.at(-1).nama} paling rendah</h2>
          <div className="antar"><p>Satu kotak satu provinsi. Makin oranye, makin besar bagian kredit UMKM yang bermasalah. Pilih provinsi buat lihat perjalanannya.</p></div>
          <Peta data={provinsi} bulan={bulan} deret={deret.provinsi} nasional={nasional} />
          <Tabel kepala="Provinsi" data={terakhir.provinsi} />
        </section>

        <section className="pita panel" id="sektor">
          <h2>{sektor[0].nama} paling tinggi, {sektor.at(-1).nama.toLowerCase()} paling rendah</h2>
          <div className="antar"><p>Persen kredit bermasalah per sektor usaha, {kini}. Oranye berarti di atas rata-rata.</p></div>
          <Sektor data={sektor} rata={total.persen} />
          <Tabel kepala="Sektor" data={terakhir.sektor} />
        </section>

        <section className="pita" id="bank">
          <h2>Persen kredit bermasalah paling tinggi di {bank[0].nama.replace("Bank", "bank")}</h2>
          <div className="antar"><p>Tiap kotak kecil mewakili satu rupiah dari Rp1.000 kredit UMKM. Yang oranye bermasalah.</p></div>
          <div className="seribu tiga">{bank.map((d) => <SeribuKotak key={d.kode} d={d} />)}</div>
        </section>
      </main>

      <footer className="pita">
        <h2>Cara baca datanya</h2>
        <ul>
          <li>Bermasalah (NPL) artinya kredit yang dicatat bank sebagai kurang lancar, diragukan, atau macet. Umumnya telat bayar lebih dari 90 hari.</li>
          <li>Persennya dihitung dari nilai rupiah, bukan jumlah peminjam.</li>
          <li>Persen bisa turun karena kreditnya dibayar, tapi juga karena bank menghapus kredit macet dari pembukuan atau nyalurin banyak kredit baru.</li>
          <li>Ini cuma kredit dari bank umum. BPR, pinjaman online, dan koperasi nggak termasuk.</li>
          <li>Empat provinsi baru di Papua masih digabung ke Papua dan Papua Barat. Sampai September 2024 ada kredit sekitar Rp3–6 triliun yang nggak tercatat provinsinya.</li>
        </ul>
        <p>
          Sumber: <a href="https://data.ojk.go.id/SJKPublic/Dataset/Dataset/Dataset/340">Portal Data OJK</a>. Proyek pribadi, nggak berafiliasi dengan OJK.
        </p>
      </footer>
    </>
  );
}
