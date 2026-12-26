const BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"];

export const angka = (n, desimal = 0) =>
  n == null ? "–" : n.toLocaleString("id-ID", { minimumFractionDigits: desimal, maximumFractionDigits: desimal });

export const persen = (n, desimal = 1) => (n == null ? "–" : angka(n, desimal) + "%");

/** 1546500000000000 -> "Rp1.547 triliun" */
export const rupiah = (n) => {
  const t = n / 1e12;
  return `Rp${angka(t, t >= 100 ? 0 : t >= 10 ? 1 : 2)} triliun`;
};

/** "2026-10" -> "Okt 2026" */
export const namaBulan = (b) => `${BULAN[+b.slice(5) - 1]} ${b.slice(0, 4)}`;

/** Selisih persen dalam poin: 0.23 -> "naik 0,2 poin" */
export function selisih(kini, lalu) {
  const d = kini - lalu;
  if (Math.abs(d) < 0.05) return "tetap";
  return `${d > 0 ? "naik" : "turun"} ${angka(Math.abs(d), 1)} poin`;
}

/** Angka sumbu yang bulat, dari 0 sampai nutup nilai terbesar. */
export function sumbu(maks, target = 4) {
  const kasar = maks / target;
  const pangkat = 10 ** Math.floor(Math.log10(kasar));
  const langkah = [1, 2, 5, 10].map((x) => x * pangkat).find((x) => x >= kasar);
  return Array.from({ length: Math.ceil(maks / langkah) + 1 }, (_, i) => i * langkah);
}

/** Ukuran usaha yang persennya berubah paling banyak sejak bulan pertama. */
export function sorotan(ukuran) {
  return Object.entries(ukuran)
    .map(([nama, d]) => ({ nama, awal: d.persen[0], akhir: d.persen.at(-1) }))
    .reduce((m, d) => (Math.abs(d.akhir - d.awal) > Math.abs(m.akhir - m.awal) ? d : m));
}

/** Judul ngikutin data, jadi tetap benar waktu ada bulan baru. */
export function judulUtama({ nama, awal, akhir }) {
  const arah = akhir > awal ? "naik" : "turun";
  return `Kredit bermasalah usaha ${nama.toLowerCase()} ${arah} dari ${persen(awal)} ke ${persen(akhir)}`;
}

/** Letak tiap provinsi di peta kotak. Satu provinsi = satu kotak sama besar. */
const PETA = [
  "AC .. .. .. .. .. .. KU .. .. .. .. .. ..",
  ".. SU .. KR .. KB KT KI .. GO SA MU .. ..",
  ".. SB RI .. .. .. KS .. SR ST .. MA PB PA",
  ".. BE JA BB .. .. .. .. SN SG .. .. .. ..",
  ".. .. SS .. .. .. .. .. .. .. .. .. .. ..",
  ".. .. LA .. JK .. .. .. .. .. .. .. .. ..",
  ".. .. .. BT JB JT JI BA NB NT .. .. .. ..",
  ".. .. .. .. .. YO .. .. .. .. .. .. .. ..",
];
export const POSISI = Object.fromEntries(
  PETA.flatMap((baris, b) => baris.split(" ").map((kode, k) => [kode, [b + 1, k + 1]])).filter(([kode]) => kode !== ".."),
);
