[← All themes](../../shared/EN.md) · [Blackhat](../README.md)

# Blackhat for AULA L99

Blackhat is an experimental 320 × 480 pixel art theme for the AULA L99 display. It includes English and Simplified Chinese menus, a folding audio panel, and a nighttime city animation. Only the earlier blue Frostline R2 theme was tested on a physical keyboard. Blackhat has passed offline checks.

| English | Simplified Chinese | Idle animation |
| :---: | :---: | :---: |
| ![English panel](../previews/Panel-EN.gif) | ![Chinese panel](../previews/Panel-ZH.gif) | ![Blackhat animation](../previews/Blackhat.gif) |

## Try it offline

Download and extract the entire project. Open `l99-blackhat/index.html` in a browser with the `previews/` directory beside it and the shared player in `shared/`. No firmware, keyboard, Python, or network connection is needed for the preview.

Choose a language. Tap the amber stopwatch, choose **5 s**, return home, and fold the panel with the center arrow. Tap the city animation once to return to the folded panel. Tap the Anonre banner to expand it.

The timer starts when the panel folds. Physical typing does not reset it. The default delay is 10 seconds. Select the crossed-out stopwatch to disable it. Settings may reset after a power cycle. Preview controls do not operate your computer or keyboard.

## Build locally

The repository contains source code and rendered previews. You must supply the matching [original V2.3 ZIP](../../inputs/README.md) for a firmware build. No previous Frostline package is required. From the repository root with Python 3.12 and a virtual environment active, run the following commands.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s l99-blackhat/tests -v
python l99-blackhat/src/build_blackhat.py
python l99-blackhat/src/build_blackhat.py --check
```

The first two commands work without firmware. The build regenerates `l99-blackhat/previews/` and writes the local package and report under `l99-blackhat/build/`. The last command compares the executable with the [archived reference](verification.json).

**Hardware warning** — Running the generated unsigned updater may erase settings or leave the display unusable. Recovery has not been tested. The build and tests never start the updater. This is an independent community project. No redistribution license has been selected.

[README in Indonesian](../README.md)
