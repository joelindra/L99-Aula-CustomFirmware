[← All themes](../README.md) · [Blackhat](../l99-blackhat/README.md)

# Frostline · AULA L99

Frostline brings an ice-blue palette, a pixel cat and a moonlit mountain lake to the **320 × 480** L99 display. This theme preserves the design and controls of **Frostline R2 LAB**. It primarily targets English menus. The added timer page uses English in both device language modes.

| Audio panel | Timer | Full screen |
| :---: | :---: | :---: |
| ![Folding Frostline panel](previews/Panel.gif) | ![Eight timer options](previews/Timer.png) | ![Moonlight on Anonre Lake](previews/Lake.gif) |

## Try Frostline

Open `l99-frostline/index.html` in a local copy of the whole project, or select **Frostline** in the [gallery](../index.html). The preview uses the English home screen and sample clock and battery values. It does not access the keyboard.

1. Tap the center arrow on the [home screen](previews/Home-EN.png) to hide volume down, mute, volume up and alarm.
2. Tap **TIMER** and choose **Off**, 5, 10, 15, 30, 60, 120 or 300 seconds. Tap **Back to home**, then fold the panel.
3. When the lake animation fills the screen, tap it once to return to the [folded panel](previews/Folded-EN.png). Tap the Anonre banner or the arrow to expand it.

The default delay is 10 seconds. The timer runs while the panel is folded. Physical typing does not reset it. GIFs uploaded through the driver are separate from the built-in lake scene.

## Hardware test status

One L99 owner confirmed the Frostline home screen, folding and expanding the panel, the lake animation after the default delay, and tap-to-return behavior. Exact timing for every preset, settings after power loss, recovery and compatibility with other revisions remain unverified.

The [package notes](docs/READ-FIRST.md) describe the controls, test coverage and risks. The [verification report](docs/verification.json) records both package digests. The modified display EXE is unsigned. Running it may erase settings or leave the display unusable.

## Build locally

Run the following commands from the **aula-l99-themes** repository root in Windows PowerShell. The reference environment uses Python 3.12 and Segoe UI Semibold at `C:/Windows/Fonts/seguisb.ttf`. Supply the two [required archives](../inputs/README.md). The R1 archive is a build input only. You do not need to install R1 on the keyboard.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B l99-frostline/src/panel_build.py
.\.venv\Scripts\python.exe -B l99-frostline/src/panel_test.py
```

The generator writes a ZIP, `verification.json` and preview images to the ignored `l99-frostline/build/` folder. It checks the EXE against the Frostline R2 executable previously used on the L99. If the digest differs, the build stops before packaging. Check your input archives, font and dependency versions.

| Reference | SHA-256 |
| --- | --- |
| ZIP with English guide | `8ea2c89fa3ff9921c3b03ab9cd6f5ed0d666b215c107f77f6ec1e3da70d2a635` |
| Original R2 ZIP | `fe50a6e722d63e2ceba66c9bda251379c865b8630655737c10316cde745c8dec` |
| Display EXE in both archives | `fcbb47abe8ec3ba72cf5ae4f7271e3a354f781dad6c9d57a5e995b91cc924716` |

The English package includes a translated `READ-FIRST.txt` guide. The updated guide changes the ZIP digest while the EXE remains identical. Offline verification checks four banks, the original 134 frames, all eight timer options and touch areas. The Python scripts never launch the updater.
