# AULA L99 Themes

[Bahasa Indonesia](../README.md) · [Contributing](../CONTRIBUTING.md) · [Local inputs](../inputs/README.md)

Choose a 320 × 480 pixel art theme. Each folder includes its own source code, previews, documentation and verification status.

| [Blackhat](../l99-blackhat/) | [Frostline](../l99-frostline/) |
| :---: | :---: |
| [![Neon panel](../l99-blackhat/previews/Panel-EN.gif)](../l99-blackhat/docs/EN.md) | [![Ice-blue panel](../l99-frostline/previews/Panel.gif)](../l99-frostline/README.md) |
| English and Simplified Chinese | Primarily English |
| Night city · Offline checks only | Alpine lake · Main flow tested on one L99 |

## Preview locally

Download and extract the complete repository. Open the top-level `index.html` in your browser. Pick a theme, select **Timer**, choose **5 s**, return home and press **Lipat** to fold the panel. Tap the animation to return. Select **Semua tema** to browse the other themes.

The preview does not need firmware, USB access, a server or Python. The timer starts when you fold the panel. Physical typing does not reset it.

## Building

Blackhat uses one matching AULA V2.3 ZIP. Frostline also requires the R1 theme archive and Segoe UI Semibold on Windows. See the [input checksums](../inputs/README.md). Run these commands from the repository root with Python 3.12 in an active virtual environment. Only run the pair of commands for your chosen theme.

```sh
python -m pip install -r requirements.txt

# Blackhat
python l99-blackhat/src/build_blackhat.py
python l99-blackhat/src/build_blackhat.py --check

# Frostline
python l99-frostline/src/panel_build.py
python l99-frostline/src/panel_test.py
```

No firmware archive or updater is distributed here. Running a generated unsigned updater could erase settings or leave the display unusable. Recovery is untested. Offline verification does not establish hardware compatibility.
