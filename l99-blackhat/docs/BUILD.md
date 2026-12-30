# Build dan verifikasi Blackhat

Contoh dijalankan di PowerShell dari akar proyek. Lingkungan acuan menggunakan Windows, Python 3.12.10, NumPy 2.5.3, dan Pillow 12.3.0. Semua proses di halaman ini berjalan tanpa koneksi ke L99.

## 1. Uji tanpa firmware

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B -m unittest discover -s l99-blackhat/tests -v
```

Lima pengujian mencakup penolakan ZIP yang salah, logo pada kedua bahasa, area sentuh timer, proses tulis dan baca 216 frame, serta kecocokan gambar simulasi dengan hasil render.

Untuk menjalankan [uji browser](../../shared/browser_smoke.py), pasang Playwright dan Chromium secara terpisah. Langkah instalasi mengunduh dependensi. Simulasi menggunakan berkas lokal.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-browser.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe -B shared/browser_smoke.py
```

Pengujian membuka katalog dan kedua tema di Chromium tanpa jendela. Alurnya mencakup pergantian bahasa, delapan pilihan timer, jeda lima detik, satu ketukan untuk kembali, dan ukuran layar 320–1130 piksel.

## 2. Buat paket secara lokal

Siapkan [ZIP sumber](../../inputs/README.md). Perintah pertama akan mengganti pratinjau di `l99-blackhat/previews/`, ZIP lokal dan laporan di `l99-blackhat/build/`. Simpan perubahan desain yang ingin dipertahankan sebelum membuat ulang paket.

```powershell
.\.venv\Scripts\python.exe -B l99-blackhat/src/build_blackhat.py
.\.venv\Scripts\python.exe -B l99-blackhat/src/build_blackhat.py --check
```

Jika ZIP berada di tempat lain, berikan lokasi yang sama pada kedua perintah.

```powershell
$source = '..\L99-Keyboard-Reset-Firmware-Update-V2.3.zip'
.\.venv\Scripts\python.exe -B l99-blackhat/src/build_blackhat.py --source $source
.\.venv\Scripts\python.exe -B l99-blackhat/src/build_blackhat.py --source $source --check
```

## 3. Baca hasil

| Berkas lokal | Fungsi |
| --- | --- |
| `l99-blackhat/build/Frostline-L99-Blackhat-R2-LAB.zip` | EXE layar, hash EXE dan catatan paket. Hanya untuk penggunaan lokal. |
| `l99-blackhat/build/verification.json` | Laporan build terbaru, termasuk hash tabel halaman dan perintah sentuh R2. |
| [l99-blackhat/docs/verification.json](verification.json) | Acuan historis Blackhat. Kolom `reference_sha256` merujuk EXE R2 yang digunakan generator terdahulu. |
| [previews](../previews/) | Gambar dan animasi yang dibaca kembali dari data hasil build. |

Generator mandiri menyusun ulang data halaman R2 dari [panel_build.py](../src/panel_build.py). Hash tabel dan perintah sentuh diperiksa terhadap acuan R2. Pemeriksa menguji empat blok, 35 halaman, 357 aset per bahasa per blok, semua frame, dan CRC. Proses juga membandingkan area di luar data layar dengan EXE asli.

| Hasil acuan | SHA-256 |
| --- | --- |
| ZIP Blackhat | `cd689514c9ee40a4c847c8cf8bfa9b361c97ebe3d1f97272b1942775fce31b93` |
| EXE Blackhat | `221a7c5ddb4473cc46995b46cfd55553ff2ff45bdb697e6c53f126811fcc57ef` |

`MATCH` menunjukkan berkas identik dengan acuan. `DIFFERENT` menunjukkan perubahan. Opsi `--check` membaca ZIP yang sudah ada, memeriksa laporan lokal jika ada, dan gagal bila EXE berbeda dari acuan. Setelah perubahan desain yang disengaja, nilai EXE akan berbeda. Jangan menimpa acuan historis untuk menghilangkan peringatan. Perbedaan ZIP saja bisa berasal dari pengemasan. Hasil uji data tidak menjamin keberhasilan pada perangkat.

## 4. Masalah umum

| Gejala | Tindakan |
| --- | --- |
| Pratinjau kosong | Buka `l99-blackhat/index.html` setelah mengekstrak seluruh proyek. Pertahankan nama berkas dan huruf besar-kecil di `l99-blackhat/previews/`. |
| `Unexpected source ZIP` | Bandingkan hash ZIP dengan [daftar input](../../inputs/README.md). Jangan mengganti hash di kode. |
| `Missing ...zip` | Periksa argumen `--source`. Untuk `--check`, buat paket lokal lebih dahulu. |
| `Animation overflow` atau `Timer overflow` | Kurangi detail grafis dan jumlah perubahan warna per baris. Jaga batas memori yang diperiksa generator. |

[Kembali ke README](../README.md)
