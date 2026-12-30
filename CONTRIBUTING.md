# Contributing to AULA L99 Themes

[← Theme gallery](README.md)

## Create a theme folder

Give each theme its own top-level folder so visitors can find it in the GitHub file list. Use a short lowercase name with hyphens, such as `l99-aurora`. The shared browser player lives in `shared/`. Keep private build inputs in `inputs/`.

```text
l99-<name>/
├── README.md
├── index.html
├── previews/
├── docs/
└── src/
```

## Add your theme to the gallery

1. Describe the design, supported languages, controls, limitations and test results in the theme README. Link back to `../README.md`.
2. Include previews for the home screen, folded panel, timer and full-screen animation. Match the case of every filename in your links.
3. For the R2 layout, start with the [Frostline page](l99-frostline/index.html) for a single-language preview or the [Blackhat page](l99-blackhat/index.html) for two languages. Set `data-home` and `data-scene` to the corresponding PNG names without extensions.
4. Add your theme and an animated preview to the [main README](README.md). Add a link to the [quick start](shared/EN.md) and a card to the [gallery](index.html). Inside `nav.grid`, use an anchor with the `card` class and the path `l99-<name>/index.html`.
5. Keep generated packages in the theme's ignored `build/` folder. Document your build inputs and reference checksums. Keep vendor firmware, device backups and USB logs out of Git.

## R2 preview assets

| PNG asset | Dimensions | Layout |
| --- | --- | --- |
| Home screen and `Timer.png` | 320 × 480 | Base screen and delay menu |
| `Digits.png` | 110 × 17 | Digits 0–9 in a horizontal row, 11 × 17 each |
| `Strips.png` | 320 × 5952 | 48 frames stacked vertically, with 8 folding, 32 folded and 8 expanding |
| Full-screen scene | 320 × 15360 | 32 frames stacked vertically, 320 × 480 each |

For two languages, include `Home-EN.png`, `Home-ZH.png`, `Menu-EN.png`, `Menu-ZH.png`, `Language-EN.png` and `Language-ZH.png`. The [player](shared/player.js) reads the language buttons on each theme page to determine which assets to load. Keep gallery navigation and simulator controls in English. Preserve the language of in-device graphics.

## Test before submitting

Run these commands from the repository root in an active Python 3.12 virtual environment.

```sh
python -m pip install -r requirements.txt -r requirements-browser.txt
python -m playwright install chromium
python -B -m unittest discover -s l99-blackhat/tests -v
python -B shared/browser_smoke.py
git status --short
git diff --cached --check
```

The [browser test](shared/browser_smoke.py) discovers top-level `l99-*` folders, opens each card and checks navigation, English control labels, timer presets, transitions and responsive layouts. Add tests for any controls specific to your theme.

Report device observations separately from offline checks. For visual changes, include updated previews for each supported language. Check the [ignore rules](.gitignore) and your rights to share any third-party assets. Do not submit personal details, device identifiers, firmware archives or updater executables, including in commit history.
