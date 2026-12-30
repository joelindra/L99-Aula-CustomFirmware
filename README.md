# AULA L99 Themes

Koleksi tema pixel art 2.5D untuk layar **320 × 480** AULA L99. Pilih gambar atau nama tema untuk membuka folder berisi panduan, animasi, kode sumber, dan hasil pengujian.

| [Blackhat](l99-blackhat/) | [Frostline](l99-frostline/) |
| :---: | :---: |
| [![Panel Blackhat](l99-blackhat/previews/Panel-EN.gif)](l99-blackhat/) | [![Panel Frostline](l99-frostline/previews/Panel.gif)](l99-frostline/) |
| Hitam, hijau fosfor, dan ungu | Biru es, biru tua, dan putih |
| [Kota malam](l99-blackhat/previews/Blackhat.gif) · [Timer](l99-blackhat/previews/Timer.png) | [Danau Anonre](l99-frostline/previews/Danau.gif) · [Timer](l99-frostline/previews/Timer.png) |
| Inggris dan Mandarin sederhana | Utamanya Inggris |
| Lulus uji offline | Alur utama diuji pada satu L99 |
| **[Buka l99-blackhat →](l99-blackhat/README.md)** | **[Buka l99-frostline →](l99-frostline/README.md)** |

[Panduan pengembang](CONTRIBUTING.md) · [Arsip sumber untuk build](inputs/README.md) · [English](shared/EN.md)

## Coba kedua tema tanpa keyboard

1. Klon repositori atau unduh dan ekstrak seluruh proyek.
2. Buka [index.html](index.html) dari folder utama di browser. Pilih kartu tema untuk menjalankan simulasi. Di halaman kode GitHub, tautan HTML membuka berkas sumber.
3. Tekan **Timer**, pilih **5 s**, lalu kembali ke beranda. Tekan **Lipat** dan tunggu lima detik.
4. Ketuk animasi untuk kembali. Gunakan **Semua tema** untuk berganti tema.

Pratinjau berjalan lokal tanpa Python, driver, koneksi USB, atau firmware. Tombol audio dan alarm tidak mengendalikan perangkat. Pilihan tema hanya berlaku di browser.

## Yang perlu diketahui sebelum build

- **Timer** mulai menghitung ketika panel dilipat. Ketikan fisik tidak mengulang hitungan. Pilihan waktu dan posisi panel belum dijamin tersimpan setelah daya diputus.
- **Sumber lokal** berbeda untuk setiap tema. [Blackhat](l99-blackhat/docs/BUILD.md) memakai ZIP asli V2.3. [Frostline](l99-frostline/README.md) juga memerlukan paket dasar R1. Repositori tidak menyertakan ZIP firmware atau updater.
- **Pengujian fisik** hanya mencakup alur utama Frostline R2 pada satu unit. Blackhat belum diuji pada perangkat fisik. Menjalankan updater modifikasi yang tidak ditandatangani berisiko menghapus pengaturan atau membuat layar tidak berfungsi. Pemulihan belum diuji.

## Tambahkan tema

Gunakan satu folder `l99-<nama>` per tema di akar repositori. Sertakan README, pratinjau, status pengujian, dan petunjuk build. Lihat [panduan kontribusi](CONTRIBUTING.md) untuk struktur folder dan cara menambahkan kartu ke katalog.

Proyek komunitas independen. Merek dan materi pihak ketiga tetap milik pemegang hak masing-masing. Belum ada lisensi distribusi ulang yang ditetapkan.
