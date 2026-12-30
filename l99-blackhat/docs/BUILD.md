# Build and verify Blackhat

[← Blackhat](../README.md) · [Required input](../../inputs/README.md) · [Package notes](READ-FIRST.md)

Run the PowerShell examples from the repository root. The reference environment used Windows, Python 3.12.10, NumPy 2.5.3 and Pillow 12.3.0. These scripts do not connect to the keyboard or launch an updater.

## 1. Test without firmware

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B -m unittest discover -s l99-blackhat/tests -v
```

Five tests cover unexpected archives, the home logo in both languages, timer touch areas, encoding and decoding all 216 frames, and consistency between the renderer and the browser images.

For the [browser test](../../shared/browser_smoke.py), install Playwright and Chromium separately. Installation downloads the dependencies. The preview then runs locally.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-browser.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe -B shared/browser_smoke.py
```

This test opens the gallery and both themes in headless Chromium. It checks language switching, all eight timer options, a five-second countdown, tap-to-return behavior and layouts from 320 to 1130 pixels wide.

## 2. Build the local package

Place the [original V2.3 archive](../../inputs/README.md) in `inputs/`. The first command regenerates the files in `l99-blackhat/previews/` and replaces the local ZIP and verification report in `l99-blackhat/build/`. Save any manual changes you want to keep first.

```powershell
.\.venv\Scripts\python.exe -B l99-blackhat/src/build_blackhat.py
.\.venv\Scripts\python.exe -B l99-blackhat/src/build_blackhat.py --check
```

If the source ZIP is stored elsewhere, pass the same path to both commands.

```powershell
$source = '..\L99-Keyboard-Reset-Firmware-Update-V2.3.zip'
.\.venv\Scripts\python.exe -B l99-blackhat/src/build_blackhat.py --source $source
.\.venv\Scripts\python.exe -B l99-blackhat/src/build_blackhat.py --source $source --check
```

## 3. Interpret the results

| File | Purpose |
| --- | --- |
| `l99-blackhat/build/Frostline-L99-Blackhat-R2-LAB.zip` | Local display EXE, its SHA-256 digest and the English `READ-FIRST.txt` guide. |
| `l99-blackhat/build/verification.json` | Latest build results and the digest of the R2 page and touch records. |
| [Reference report](verification.json) | Original and English package digests. The historical `reference_sha256` field identifies the R2 EXE used by the earlier generator. |
| [Previews](../previews/) | Images and animations decoded from the generated display data. |

The generator reconstructs R2 pages using [panel_build.py](../src/panel_build.py) and compares the page and touch records with the R2 reference. Verification covers four display banks, 35 pages, 357 assets per language per bank, all animation frames and CRC values. The verifier also compares everything outside the display banks against the original EXE.

| Reference | SHA-256 |
| --- | --- |
| ZIP with English guide | `6963c41a6fe218914d2a5804fb5988dfa8f5d24b118f87922e0ab946a16b5f9b` |
| Original ZIP | `cd689514c9ee40a4c847c8cf8bfa9b361c97ebe3d1f97272b1942775fce31b93` |
| Display EXE in both archives | `221a7c5ddb4473cc46995b46cfd55553ff2ff45bdb697e6c53f126811fcc57ef` |

A ZIP marked `MATCH` matches one of the two reference archives. Both contain the same executable. The English guide changes the ZIP digest. A `DIFFERENT` result means the file differs from the listed references.

The `--check` option reads the existing ZIP, compares the local report if present, and fails if the EXE differs from the reference. An intentional design change produces a different EXE. Keep the original reference for comparison. Offline checks do not establish hardware compatibility.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Blank preview | Extract the entire project and open `l99-blackhat/index.html`. Check filename capitalization in `l99-blackhat/previews/`. |
| `Unexpected source ZIP` | Compare the source archive with the [expected digest](../../inputs/README.md). Keep the reference digest in the code unchanged. |
| `Missing ...zip` | Check the `--source` path. Build the local package before running `--check`. |
| `Animation overflow` or `Timer overflow` | Reduce the image detail or the number of color changes per row. Keep the generator's memory bounds intact. |
