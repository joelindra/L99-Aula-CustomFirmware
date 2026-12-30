[← Katalog tema](../README.md) · [Frostline](../l99-frostline/README.md)

# Blackhat · AULA L99

Tema pixel art 2.5D untuk layar **320 × 480** AULA L99. Ikon hijau fosfor, topi dan masker tanpa teks, panel audio lipat, serta animasi kota malam saat panel terlipat. Dibangun di atas tata letak Frostline R2 LAB.

**[Pratinjau interaktif](index.html)** · [Panduan build](docs/BUILD.md) · [Laporan verifikasi](docs/verification.json) · [English](docs/EN.md)

| English | 简体中文 | Animasi layar penuh |
| :---: | :---: | :---: |
| ![Transisi panel dalam bahasa Inggris](previews/Panel-EN.gif) | ![Transisi panel dalam bahasa Mandarin sederhana](previews/Panel-ZH.gif) | ![Animasi Blackhat di depan laptop dengan latar kota malam](previews/Blackhat.gif) |

> **Status LAB** · Blackhat telah diuji secara offline. Pengujian fisik yang berhasil sebelumnya berlaku untuk Frostline R2 biru es. Blackhat belum diuji di keyboard fisik. Repositori ini tidak menyertakan ZIP firmware AULA atau EXE updater.

## Coba tanpa keyboard

1. Unduh dan ekstrak seluruh koleksi, atau klon repositori.
2. Buka `l99-blackhat/index.html` di browser. Pertahankan folder `previews/` serta `shared/` di lokasi aslinya. GitHub menampilkan kode saat tautan HTML dibuka dari halaman repositori.
3. Pilih **English** atau **简体中文**. Ketuk ikon stopwatch amber, pilih **5 s**, lalu ketuk ikon rumah.
4. Ketuk panah tengah di atas tombol volume. Setelah lima detik, adegan kota memenuhi layar. Ketuk sekali untuk kembali, lalu ketuk banner Anonre untuk membuka panel.

Pratinjau berjalan secara lokal tanpa Python, server, driver atau akses USB. Jam dan baterai menggunakan contoh. Tombol audio dan alarm dalam simulasi tidak mengirim perintah ke perangkat.

## Kontrol dan tampilan

| Bagian | Perilaku |
| --- | --- |
| [Beranda](previews/Home-EN.png) | Sepuluh pintasan dan logo topi bermasker di kanan bawah. Empat tombol bawah menggunakan pemetaan audio dan alarm R2. |
| [Panel terlipat](previews/Folded-ZH.png) | Panah atas dan banner Anonre membuka panel. Transisi lipat dan buka masing-masing memakai delapan frame. |
| [Timer](previews/Timer.png) | Jeda awal 10 detik. Pilihan 5, 10, 15, 30, 60, 120, atau 300 detik. Stopwatch dicoret mematikan timer. |
| [Pengaturan Inggris](previews/Menu-EN.png) · [Mandarin](previews/Menu-ZH.png) | Dua bahasa bawaan V2.3 dengan simbol bersama pada kontrol tambahan. |
| [Pembuka](previews/Boot.gif) · [Bola dunia](previews/Globe.gif) | Animasi internal 76 dan 50 frame. Adegan kota memakai 32 frame dengan interval 100 ms. |

**Batasan timer** — Waktu dihitung sejak panel dilipat. Ketikan fisik tidak memulai ulang hitungan. Pilihan waktu dan posisi panel belum dijamin bertahan setelah daya terputus. Adegan kota tersemat dalam tema dan terpisah dari GIF yang diunggah lewat driver.

## Untuk pengembang

Kode sumber ada di [src](src/). Pemeriksaan berikut dapat dijalankan tanpa firmware, menggunakan Python 3.12 dan dependensi di [requirements.txt](../requirements.txt). Contoh ini menggunakan PowerShell dari akar proyek.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B -m unittest discover -s l99-blackhat/tests -v
```

Untuk membuat paket layar, siapkan [ZIP AULA V2.3 yang cocok](../inputs/README.md) milik sendiri. Generator menyusun halaman R2 dari kode sumber. Folder Frostline lain, paket R1, dan EXE R2 tidak diperlukan. Lihat [panduan build dan pengujian browser](docs/BUILD.md).

**Risiko perangkat** — Generator tidak menjalankan updater. Menjalankan EXE hasil build dapat menulis ulang memori layar, menghapus data, atau membuat layar tidak berfungsi. EXE modifikasi tidak ditandatangani dan pemulihan belum diuji. Baca [catatan paket](docs/BACA-DULU.md) sebelum mempertimbangkan pengujian fisik.

## Berkontribusi

Sertakan langkah reproduksi, bahasa yang dipilih, dan hasil yang diharapkan. Untuk perubahan visual, lampirkan pratinjau Inggris dan Mandarin. Periksa [daftar pengecualian Git](../.gitignore) dan hindari mengunggah firmware, log USB, nomor seri, atau konfigurasi pribadi.

Proyek komunitas independen. Merek AULA dan materi pihak ketiga tetap menjadi milik pemegang hak masing-masing. Repositori ini belum menetapkan lisensi distribusi ulang.
