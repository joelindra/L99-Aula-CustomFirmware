[← Katalog tema](../README.md) · [Blackhat](../l99-blackhat/README.md)

# Frostline · AULA L99

Tema biru es dengan ikon pixel art, kucing, pegunungan, dan animasi danau Anonre. Varian ini mempertahankan desain dan perilaku paket **Frostline R2 LAB**. Desain terutama untuk menu Inggris. Timer tambahan berbahasa Inggris pada kedua pilihan bahasa perangkat.

| Panel audio | Timer | Layar penuh |
| :---: | :---: | :---: |
| ![Panel lipat Frostline](previews/Panel.gif) | ![Delapan pilihan jeda](previews/Timer.png) | ![Danau Anonre](previews/Danau.gif) |

## Pratinjau

Buka `l99-frostline/index.html` dari salinan lengkap proyek, atau pilih **Frostline** dari [katalog lokal](../index.html). Pratinjau menggunakan gambar beranda Inggris, jam dan baterai contoh. Tidak ada akses ke keyboard.

1. Ketuk panah tengah pada [beranda](previews/Terbuka.png) untuk melipat kontrol volume turun, senyap, volume naik, dan alarm.
2. Ketuk **TIMER** untuk memilih **Off**, 5, 10, 15, 30, 60, 120, atau 300 detik. Ketuk **Back to home** lalu lipat panel.
3. Setelah jeda, animasi danau memenuhi layar. Ketuk untuk kembali ke [panel terlipat](previews/Terlipat.png). Ketuk tulisan Anonre atau panah atas untuk membuka panel.

Jeda bawaan 10 detik. Timer berjalan selama panel terlipat. Ketikan fisik tidak mereset waktu. GIF yang diunggah melalui driver terpisah dari animasi danau.

## Status perangkat

Pemilik satu L99 mengonfirmasi menu Frostline, lipat dan buka panel, animasi danau dengan jeda bawaan, serta ketukan kembali ke panel terlipat. Semua durasi belum diukur di perangkat. Penyimpanan lintas daya, pemulihan, dan kecocokan dengan revisi lain belum terverifikasi.

[Catatan paket](docs/BACA-DULU.md) berasal dari sebelum pengujian fisik. Isinya dipertahankan untuk mereproduksi paket acuan. [Laporan verifikasi](docs/verification.json) mencatat hash paket dan hasil pemeriksaan data. EXE layar hasil modifikasi tidak bertanda tangan digital. Menjalankannya dapat menghapus pengaturan atau membuat layar tidak berfungsi.

## Build lokal

Jalankan dari akar **aula-l99-themes** di Windows dengan Python 3.12 dan font Segoe UI Semibold di `C:/Windows/Fonts/seguisb.ttf`. Siapkan dua [ZIP masukan](../inputs/README.md) milik sendiri. R1 adalah bahan build dan tidak perlu dipasang di keyboard.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B l99-frostline/src/panel_build.py
.\.venv\Scripts\python.exe -B l99-frostline/src/panel_test.py
```

Generator menulis ZIP, laporan dan gambar di `l99-frostline/build/`. Folder tersebut diabaikan Git. Keluaran diperiksa terhadap EXE Frostline yang pernah digunakan di L99. Jika hash EXE berbeda, pembuatan paket acuan dihentikan. Periksa versi sumber, font, dan dependensi.

| Acuan | SHA-256 |
| --- | --- |
| ZIP Frostline R2 | `fe50a6e722d63e2ceba66c9bda251379c865b8630655737c10316cde745c8dec` |
| EXE layar | `fcbb47abe8ec3ba72cf5ae4f7271e3a354f781dad6c9d57a5e995b91cc924716` |

Pemeriksaan membaca ulang empat blok, 134 frame asli, delapan pilihan timer dan area sentuh. Skrip Python tidak menjalankan updater.
