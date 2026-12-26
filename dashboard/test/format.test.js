import test from "node:test";
import assert from "node:assert/strict";
import { judulUtama, namaBulan, persen, POSISI, rupiah, selisih, sorotan, sumbu } from "../src/format.js";

test("format angka dan bulan", () => {
  assert.equal(rupiah(1546500000000000), "Rp1.547 triliun");
  assert.equal(rupiah(67760000000000), "Rp67,8 triliun");
  assert.equal(persen(4.38, 2), "4,38%");
  assert.equal(namaBulan("2026-10"), "Okt 2026");
  assert.equal(selisih(4.45, 4.22), "naik 0,2 poin");
  assert.equal(selisih(3.91, 4.16), "turun 0,3 poin");
  assert.equal(selisih(6.25, 6.25), "tetap");
});

test("judul ngambil perubahan terbesar dan ngikutin arahnya", () => {
  const naik = { Mikro: { persen: [2.4, 3, 4.1] }, Kecil: { persen: [3.8, 4, 4] } };
  assert.equal(judulUtama(sorotan(naik)), "Kredit bermasalah usaha mikro naik dari 2,4% ke 4,1%");
  const turun = { Mikro: { persen: [2.4, 2.5] }, Menengah: { persen: [5.8, 4.8] } };
  assert.equal(judulUtama(sorotan(turun)), "Kredit bermasalah usaha menengah turun dari 5,8% ke 4,8%");
});

test("sumbu mulai dari nol dan nutup nilai terbesar", () => {
  const s = sumbu(7.3);
  assert.equal(s[0], 0);
  assert.ok(s.at(-1) >= 7.3);
});

test("peta punya 34 provinsi, nggak ada yang numpuk", () => {
  assert.equal(Object.keys(POSISI).length, 34);
  assert.equal(new Set(Object.values(POSISI).map(String)).size, 34);
});
