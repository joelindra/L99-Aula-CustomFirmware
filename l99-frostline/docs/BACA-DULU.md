# Frostline L99 Panel R2 · Paket laboratorium

**Belum lulus uji pada keyboard. Tunda flash pada unit utama.** Berkas EXE di dalam arsip ini merupakan modifikasi lokal atas updater layar AULA L99 V2.3 yang diberikan pemilik. EXE asal dan hasilnya tidak ditandatangani. Ini bukan rilis resmi AULA. Menjalankan updater dapat menulis seluruh memori layar, menghapus media dan setelan, atau membuat layar tidak dapat digunakan. Jangan menonaktifkan perlindungan Windows.

## Perubahan terhadap paket visual sebelumnya

| Lokasi | Perilaku yang dirancang |
| --- | --- |
| Beranda | Ketuk panah tengah di atas tombol volume. Empat kontrol volume turun, mute, volume naik, dan alarm tetap memakai perintah asli. |
| Melipat | Delapan frame pada interval 50 ms. Ketukan pada area tombol bawah diabaikan saat transisi. |
| Terlipat | Animasi Anonre 32 frame. Ketuk panah atau tulisan untuk membuka. Sepuluh pintasan beranda mempertahankan pemetaan aslinya. |
| Membuka | Delapan frame pada interval 50 ms lalu kembali ke beranda. Bila transisi berhenti, area jam di atas memiliki tombol kembali, selama sistem sentuh merespons. |
| TIMER | Pilih Off, 5, 10, 15, 30, 60, 120, atau 300 detik. Angka 000 berarti Off. Tekan Back to home, lalu lipat panel untuk memulai. Nilai awal 10 detik. |
| Layar penuh | Animasi danau Anonre, 32 frame, interval 100 ms. Ketukan pertama dirancang untuk kembali ke panel terlipat dan memulai hitungan baru. |

Angka waktu di atas adalah target dalam data. Pratinjau dibuat dari hasil pembacaan ulang data dengan jam dan baterai contoh. Performa renderer serta waktu aktual belum diukur pada L99.

## Hal yang belum terintegrasi

- Timer berjalan di halaman terlipat. Tidak ada penghubung yang terverifikasi ke aktivitas ketikan fisik. Tetap mengetik dapat membiarkan timer mencapai batas. Timer ini tidak menggantikan screensaver global bawaan.
- Adegan danau tersemat di paket. Mengganti GIF lewat driver tidak mengganti adegan timer. Tombol Motion dan pengaturan asli untuk media pengguna tetap dipertahankan.
- Setelah keluar dari submenu, tujuan kembali bawaan tetap beranda terbuka. Tidak ada penyimpanan baru ke memori permanen. Jangan mengandalkan posisi panel atau pilihan timer setelah restart.
- Ikon beranda tetap statis. Aplikasi Windows, sensor PC, slider volume tambahan dan menu profil Frostline V3 tidak dimasukkan. Tema terutama untuk menu Inggris. Halaman timer baru berbahasa Inggris untuk kedua pilihan bahasa.
- Tidak ada jaminan lima halaman baru dikenali oleh kode pengontrol khusus AULA. Lokasi variabel 0x380–0x385 dipilih setelah memeriksa tabel dan isi awalnya. Pemakaian internal oleh program MCU saat berjalan belum dapat dipastikan. Versi driver lain dengan label V2.3 tidak otomatis cocok.

## Pemeriksaan yang telah dilakukan

Pembacaan ulang paket, perbandingan kode EXE dan MCU terhadap sumber, pemeriksaan CRC32 dengan dua implementasi, pemeriksaan batas data dan posisi tombol, serta simulasi alur menggunakan catatan biner. Animasi lama 50 frame dikompresi ulang ke format LT dan dibandingkan per piksel. Total 134 frame dari paket visual R1 dipertahankan. Pengujian ini tidak mengeksekusi firmware atau membaca kembali chip fisik.

## Sebelum uji perangkat

1. Gunakan unit uji yang memiliki jalur pemulihan yang diketahui dan cocok dengan ZIP asli. Simpan ZIP asli di tempat terpisah bersama salinan media dan konfigurasi pribadi. ZIP asli tidak memuat cadangan kondisi keyboard saat ini.
2. SHA-256 ZIP dasar adalah d603381874776c6b3dc7d81319e7fbcd075fbb94c1dc774d055833ae29f186c4. Paket ini khusus layar. Jangan masukkan ke updater kontrol keyboard dan jangan memasang R1 terlebih dahulu.
3. Ekstrak paket uji ke direktori terpisah. Periksa SHA-256 EXE menggunakan Get-FileHash dan cocokkan dengan .sha256. Hasil sama hanya memastikan file tidak berubah sejak dibuat.
4. Uji penerimaan data, ketersediaan memori, mode pemulihan dan pembaruan pada unit uji sebelum dipakai sehari-hari. Hentikan sebelum menulis jika updater tidak mengenali unit atau terdapat peringatan. AULA mendokumentasikan prosedur untuk firmware resmi di https://aulastar.com/faq/818.html dan tidak mengesahkan modifikasi ini.
5. Jika proses penulisan sudah berjalan, jangan memutus kabel, menutup paksa updater atau mematikan daya. Jika terjadi kesalahan, simpan pesan terakhir dan hubungi dukungan AULA. Pemulihan memakai paket asli hanya mungkin bila perangkat masih dapat masuk ke mode pembaruan dan prosesnya sesuai. Belum ada uji pemulihan.

## Daftar uji penerimaan pada unit cadangan

- Periksa layar awal dan pemilihan bahasa, sepuluh ikon, kecerahan dan alarm. Bandingkan kedua bahasa. Uji kontrol audio dengan volume awal rendah.
- Lipat dan buka 20 kali. Ketuk pada tepi panah, tulisan, tombol TIMER dan empat posisi tombol volume atau alarm saat terlipat. Tidak boleh ada perintah audio tersembunyi.
- Uji setiap jeda dengan stopwatch. Bangunkan layar pada keempat posisi tombol dan pastikan sentuhan pertama tidak mengatur volume. Coba bersamaan dengan alarm, screensaver bawaan, perpindahan koneksi dan pengisian daya.
- Cek kembali setelah masuk submenu, mematikan perangkat, lalu menyalakannya. Catat versi layar dan semua perbedaan dengan pratinjau.

## Referensi format

Manual Levetop UI_Editor-II V2.10, bagian 6.1, 6.5, 6.14, 6.15, 10.6.8 dan 10.6.9. https://www.levetop.cn/uploadfiles/2023/10/UI_Editor-II_ENG_V2.10.pdf

Rujukan tersebut menjelaskan widget generik. Perilaku firmware khusus L99 masih memerlukan verifikasi perangkat.
