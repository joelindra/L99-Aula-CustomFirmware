# Arsip lokal

[← Katalog](../README.md) · [Blackhat](../l99-blackhat/docs/BUILD.md) · [Frostline](../l99-frostline/README.md)

Pratinjau browser dan unit test tidak memerlukan firmware. Untuk membuat paket, letakkan arsip milik sendiri dalam folder `inputs/` di akar repositori. Kedua generator membaca isi ZIP secara langsung.

| Masukan | Blackhat | Frostline |
| --- | :---: | :---: |
| `L99-Keyboard-Reset-Firmware-Update-V2.3.zip` | Ya | Ya |
| `L99-Frostline-Anonre-V23-EXPERIMENTAL.zip` | — | Ya |

| Arsip | SHA-256 |
| --- | --- |
| V2.3 | `d603381874776c6b3dc7d81319e7fbcd075fbb94c1dc774d055833ae29f186c4` |
| R1 | `49ca8a5094b8208479b74d5d3a3412766eb9bb19e818eecd47e9c2a825772409` |

Periksa dari akar repositori dengan PowerShell.

```powershell
Get-ChildItem -Path .\inputs\*.zip -File | Get-FileHash -Algorithm SHA256
```

Paket lain berlabel V2.3 dapat mempunyai isi berbeda. Pertahankan nama dan isi ZIP asli. EXE reset pengontrol keyboard terpisah dari masukan yang digunakan di sini. Hanya README ini yang disertakan dari folder `inputs/` dalam Git.
