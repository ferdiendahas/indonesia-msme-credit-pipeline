import { useEffect, useRef, useState } from "react";
import { POSISI, angka, namaBulan, persen, rupiah, selisih, sumbu } from "./format.js";

/** Lebar wadah dalam piksel, biar teks grafik nggak ikut mengecil di HP. */
function useLebar() {
  const ref = useRef(null);
  const [lebar, setLebar] = useState(560);
  useEffect(() => {
    const pengamat = new ResizeObserver(([e]) => setLebar(e.contentRect.width));
    pengamat.observe(ref.current);
    return () => pengamat.disconnect();
  }, []);
  return [ref, lebar];
}

/** Warna panas: t = 0 (pucat) sampai 1 (oranye penuh). Teksnya hitam kalau kotaknya udah terang. */
const hangat = (t) => ({ className: `hangat${t > 0.72 ? " penuh" : ""}`, style: { "--t": t.toFixed(3) } });

/** Pembuka: satu tiang per bulan. Bulan pertama dan terakhir disorot. */
export function Kolom({ bulan, nilai, skala }) {
  const [aktif, setAktif] = useState(null);
  const akhir = nilai.length - 1;
  const berlabel = aktif == null ? [0, akhir] : [aktif];
  return (
    <div className="kolom" role="img" onPointerLeave={() => setAktif(null)}
      aria-label={`${namaBulan(bulan[0])} ${persen(nilai[0])}, ${namaBulan(bulan[akhir])} ${persen(nilai[akhir])}`}>
      {nilai.map((n, i) => (
        <span key={bulan[i]} className={berlabel.includes(i) ? "tiang sorot" : "tiang"}
          onPointerEnter={() => setAktif(i)} onPointerDown={() => setAktif(i)}>
          {berlabel.includes(i) && (
            <b className={i < 5 ? "kiri" : i > akhir - 5 ? "kanan" : ""} style={{ bottom: `${(n / skala) * 84}%` }}>
              {persen(n, 2)}<small>{namaBulan(bulan[i])}</small>
            </b>
          )}
          <i style={{ height: `${(n / skala) * 84}%` }} />
        </span>
      ))}
    </div>
  );
}

/** Garis satu kelompok (oranye) dibanding nasional (hitam). */
export function Garis({ bulan, utama, nama, nasional }) {
  const [ref, lebar] = useLebar();
  const [aktif, setAktif] = useState(null);
  const tinggi = 240, kiri = 34, kanan = 8, atas = 12, bawah = 26;
  const akhir = bulan.length - 1;
  const garis = sumbu(Math.max(...utama, ...nasional), 3);
  const x = (i) => kiri + (i / akhir) * (lebar - kiri - kanan);
  const y = (v) => tinggi - bawah - (v / garis.at(-1)) * (tinggi - atas - bawah);
  const jalur = (d) => d.map((v, i) => `${i ? "L" : "M"}${x(i).toFixed(1)} ${y(v).toFixed(1)}`).join("");
  const batasi = (i) => Math.max(0, Math.min(akhir, i));
  const geser = (e) => {
    const px = e.clientX - e.currentTarget.getBoundingClientRect().left;
    setAktif(batasi(Math.round(((px - kiri) / (lebar - kiri - kanan)) * akhir)));
  };
  const tombol = (e) => {
    const arah = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
    if (!arah) return;
    e.preventDefault();
    setAktif((i) => batasi((i ?? akhir) + arah));
  };
  const p = aktif ?? akhir;
  return (
    <div ref={ref}>
      <svg className="kurva" height={tinggi} role="img" tabIndex={0}
        aria-label={`Persen kredit bermasalah ${nama} dibanding nasional. Pakai panah kiri dan kanan buat baca.`}
        onPointerMove={geser} onPointerDown={geser} onPointerLeave={() => setAktif(null)} onKeyDown={tombol} onBlur={() => setAktif(null)}>
        {garis.map((v) => (
          <g key={v}>
            <line x1={kiri} x2={lebar - kanan} y1={y(v)} y2={y(v)} className="kisi" />
            <text x={kiri - 6} y={y(v) + 4} textAnchor="end">{persen(v, 0)}</text>
          </g>
        ))}
        {bulan.map((b, i) => b.endsWith("-01") && <text key={b} x={x(i)} y={tinggi - 6} textAnchor="start">{b.slice(0, 4)}</text>)}
        {aktif != null && <line x1={x(p)} x2={x(p)} y1={atas} y2={tinggi - bawah} className="penunjuk" />}
        <path d={jalur(nasional)} className="jalur banding" />
        <path d={jalur(utama)} className="jalur utama" />
        <circle cx={x(p)} cy={y(nasional[p])} r="4" className="titik" />
        <circle cx={x(p)} cy={y(utama[p])} r="5" className="titik utama" />
      </svg>
      <p className="baca" aria-live="polite">
        {namaBulan(bulan[p])}: <i className="kunci utama" />{nama} <b>{persen(utama[p], 2)}</b>, <i className="kunci" />nasional <b>{persen(nasional[p], 2)}</b>
      </p>
    </div>
  );
}

/** Batang per sektor, dengan satu garis rata-rata yang nembus semua baris. */
export function Sektor({ data, rata }) {
  const maks = Math.max(...data.map((d) => d.persen));
  return (
    <ul className="sektor" style={{ "--rata": `${(rata / maks) * 100}%` }}>
      <li className="kepala"><span /><span className="rel"><span>Rata-rata {persen(rata)}</span></span><span /><span>dari setahun lalu</span></li>
      {data.map((d) => (
        <li key={d.kode} className={d.persen > rata ? "di-atas" : ""} title={`${rupiah(d.npl)} dari ${rupiah(d.kredit)}`}>
          <span>{d.nama}</span>
          <span className="rel"><i style={{ width: `${(d.persen / maks) * 100}%` }} /></span>
          <b>{persen(d.persen)}</b>
          <span className="ubah">{selisih(d.persen, d.persen_lalu)}</span>
        </li>
      ))}
    </ul>
  );
}

/** Seribu kotak. Yang oranye = yang bermasalah. */
export function SeribuKotak({ d }) {
  const buruk = Math.round(d.persen * 10);
  const kotak = (dari, sampai) =>
    Array.from({ length: sampai - dari }, (_, i) => `M${((dari + i) % 40) * 6} ${Math.floor((dari + i) / 40) * 6}h4v4h-4z`).join("");
  return (
    <div>
      <h3>{d.nama}</h3>
      <strong>Rp{buruk}</strong>
      <span>bermasalah dari tiap Rp1.000 kredit</span>
      <svg viewBox="0 0 238 148" aria-hidden="true">
        <path d={kotak(0, buruk)} className="macet" />
        <path d={kotak(buruk, 1000)} className="biasa" />
      </svg>
      <p>Total kredit {rupiah(d.kredit)}, {d.pertumbuhan < 0 ? "turun" : "naik"} {persen(Math.abs(d.pertumbuhan))} dalam setahun.</p>
    </div>
  );
}

/** Peta kotak: tiap provinsi sama besar, jadi yang kecil tetap kelihatan. */
export function Peta({ data, bulan, deret, nasional }) {
  const [kode, setKode] = useState(data[0].kode);
  const nilai = data.map((d) => d.persen);
  const [bawah, atas] = [Math.min(...nilai), Math.max(...nilai)];
  const d = data.find((w) => w.kode === kode);
  return (
    <div className="peta-wadah">
      <div>
        <div className="peta">
          {data.map((w) => {
            const warna = hangat(0.06 + 0.94 * ((w.persen - bawah) / (atas - bawah)));
            const [gridRow, gridColumn] = POSISI[w.kode];
            return (
              <button key={w.kode} type="button" className={warna.className} style={{ ...warna.style, gridRow, gridColumn }}
                title={w.nama} aria-pressed={w.kode === kode} aria-label={`${w.nama}, ${persen(w.persen)}`}
                onClick={() => setKode(w.kode)} onPointerEnter={(e) => e.pointerType === "mouse" && setKode(w.kode)}>
                {w.kode}
              </button>
            );
          })}
        </div>
        <div className="skala"><span>{persen(bawah)}</span><i /><span>{persen(atas)}</span></div>
      </div>
      <div className="rincian">
        <h3>{d.nama}</h3>
        <strong>{persen(d.persen)}</strong>
        <p>
          {rupiah(d.npl)} bermasalah dari {rupiah(d.kredit)}. Urutan {angka(data.indexOf(d) + 1)} dari {data.length} provinsi,{" "}
          {selisih(d.persen, d.persen_lalu)} dari setahun lalu.
        </p>
        <Garis bulan={bulan} nama={d.nama} utama={deret[kode].persen} nasional={nasional} />
      </div>
    </div>
  );
}
