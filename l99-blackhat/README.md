[← All themes](../README.md) · [Frostline](../l99-frostline/README.md)

# Blackhat · AULA L99

Blackhat pairs neon green icons with violet shadows and amber controls on the L99's **320 × 480** display. The lower-right corner of the home screen shows a [hat and mask](previews/Logo.png) with no caption. The Anonre wordmark appears when you fold the panel.

[Preview controls](docs/EN.md) · [Build guide](docs/BUILD.md) · [Verification report](docs/verification.json) · [Package notes](docs/READ-FIRST.md)

| English | Simplified Chinese | Full screen |
| :---: | :---: | :---: |
| ![English audio panel](previews/Panel-EN.gif) | ![Simplified Chinese audio panel](previews/Panel-ZH.gif) | ![Animated city skyline and laptop](previews/Blackhat.gif) |

**Test status** — Blackhat has passed offline checks. It has not been tested on a physical keyboard. The earlier hardware test used the blue Frostline R2 display package.

## Try Blackhat

1. Download and extract the entire repository or clone it locally.
2. Open `l99-blackhat/index.html` in your browser. Keep the adjacent `previews/` directory and the repository's `shared/` folder in place.
3. Select **English** or **Simplified Chinese**. Tap the amber stopwatch, select **5 s**, then tap the home icon.
4. Tap the center arrow above the audio controls. After five seconds, the city scene fills the screen. Tap once to return, then tap the Anonre banner to expand the panel.

The preview uses local images, a sample clock and a sample battery level. It does not use USB or send volume or alarm commands.

## Display controls

| Screen | Behavior |
| --- | --- |
| [Home](previews/Home-EN.png) | Ten shortcuts and four controls for volume down, mute, volume up and alarm retain the R2 mappings. |
| [Folded panel](previews/Folded-ZH.png) | Tap the up arrow or the Anonre banner to expand the panel. Folding and expanding each take eight frames. |
| [Timer](previews/Timer.png) | Choose 5, 10, 15, 30, 60, 120 or 300 seconds. The default is 10 seconds. The crossed-out stopwatch turns the timer off. |
| [Settings in English](previews/Menu-EN.png) · [Settings in Chinese](previews/Menu-ZH.png) | The menu follows the two built-in V2.3 language options. The extra controls use shared symbols. |
| [Startup](previews/Boot.gif) · [Globe](previews/Globe.gif) | The startup sequence has 76 frames and the globe has 50. The city animation has 32 frames at 100 ms each. |

The timer starts when the panel folds. Physical typing does not reset it. The delay and panel position may reset after a power cycle. The city animation is independent of GIFs uploaded through the driver.

## Development

The [generator](src/build_blackhat.py) builds R2 pages directly from the [original V2.3 ZIP](../inputs/README.md). No earlier Frostline package is required. Follow the [build guide](docs/BUILD.md) to run unit tests, preview tests and package verification.

**Hardware warning** — The generator never runs the updater. Running the unsigned EXE can erase settings or leave the display unusable. Recovery has not been tested. Read the [package notes](docs/READ-FIRST.md) before considering a hardware test.

For visual changes, include both language previews and follow the [contributing guide](../CONTRIBUTING.md).
