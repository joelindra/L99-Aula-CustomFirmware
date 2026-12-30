# Menambahkan tema AULA L99

[← Katalog tema](README.md)

## Struktur

Setiap tema memiliki folder sendiri di akar repositori agar langsung terlihat di GitHub. Gunakan nama pendek dengan huruf kecil dan tanda hubung, misalnya `l99-aurora`. Folder `shared/` berisi kode pratinjau bersama. Arsip pribadi untuk build berada di `inputs/`.

```text
l99-<nama>/
├── README.md
├── index.html
├── previews/
├── docs/
└── src/
```

## Daftar perubahan

1. Buat folder tema. Di README, jelaskan tampilan, bahasa, kontrol, batasan dan hasil uji. Sertakan tautan kembali ke `../README.md`.
2. Siapkan gambar beranda, panel terlipat, timer, dan animasi di `previews/`. Gunakan nama berkas dengan huruf besar-kecil yang sama persis dengan tautannya.
3. Untuk panel R2, gunakan [halaman Frostline](l99-frostline/index.html) sebagai contoh tema satu bahasa atau [halaman Blackhat](l99-blackhat/index.html) untuk dua bahasa. Arahkan `data-home` dan `data-scene` ke nama PNG tanpa ekstensi.
4. Tambahkan gambar dan tautan di [README utama](README.md) dan [katalog Inggris](shared/EN.md). Tambahkan kartu dengan tautan `l99-<nama>/index.html` di [halaman utama](index.html). Kartu menggunakan kelas `card` dan berada dalam `nav.grid`.
5. Pisahkan aset sumber dari keluaran `build/`. Sertakan checksum serta cara mereproduksi hasil jika tema punya generator. Simpan arsip vendor, hasil build, cadangan dan log perangkat di luar Git.

## Format pratinjau R2

| Aset PNG | Ukuran | Isi |
| --- | --- | --- |
| Beranda dan `Timer.png` | 320 × 480 | Layar dasar dan menu jeda |
| `Digits.png` | 110 × 17 | Angka 0–9 berjajar, masing-masing 11 × 17 |
| `Strips.png` | 320 × 5952 | 48 frame vertikal, terdiri dari 8 lipat, 32 terlipat, 8 buka |
| Adegan layar penuh | 320 × 15360 | 32 frame vertikal berukuran 320 × 480 |

Untuk dua bahasa, sertakan `Home-EN`, `Home-ZH`, `Menu-EN`, `Menu-ZH`, `Language-EN`, dan `Language-ZH` dalam format PNG. [Pemutar](shared/player.js) menggunakan tombol bahasa pada halaman tema untuk menentukan aset tambahan.

## Pemeriksaan sebelum publikasi

Jalankan dari akar repositori dalam lingkungan Python 3.12 yang aktif.

```powershell
python -m pip install -r requirements.txt -r requirements-browser.txt
python -m playwright install chromium
python -B -m unittest discover -s l99-blackhat/tests -v
python -B shared/browser_smoke.py
git status --short
git diff --cached --check
```

[Uji browser](shared/browser_smoke.py) menemukan semua folder `l99-*`, membuka kartu masing-masing, dan memeriksa navigasi, timer serta transisi panel. Jika tema memakai kontrol berbeda, tambahkan pengujian yang sesuai. Catat uji fisik secara terpisah dari pengujian data dan simulasi.

Periksa [aturan Git](.gitignore) dan hak distribusi aset sebelum berbagi. Hindari data pribadi, ZIP firmware dan updater di repositori, termasuk riwayat commit.
