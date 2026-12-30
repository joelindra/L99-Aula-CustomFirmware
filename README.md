# AULA L99 Themes

A collection of 2.5D pixel art themes for the **320 × 480 display** on the AULA L99 keyboard. Choose a theme to explore its animations, controls, source code and test results.

| [Blackhat](l99-blackhat/) | [Frostline](l99-frostline/) |
| :---: | :---: |
| [![Blackhat panel folding into the Anonre banner](l99-blackhat/previews/Panel-EN.gif)](l99-blackhat/) | [![Frostline panel folding into the mountain scene](l99-frostline/previews/Panel.gif)](l99-frostline/) |
| Neon green and violet on black | Ice blue and white on navy |
| [Night city](l99-blackhat/previews/Blackhat.gif) · [Timer](l99-blackhat/previews/Timer.png) | [Anonre Lake](l99-frostline/previews/Lake.gif) · [Timer](l99-frostline/previews/Timer.png) |
| English and Simplified Chinese | Primarily English |
| Offline checks passed | Main controls tested on one L99 |
| **[Explore Blackhat →](l99-blackhat/README.md)** | **[Explore Frostline →](l99-frostline/README.md)** |

[Quick start](shared/EN.md) · [Build inputs](inputs/README.md) · [Contributing](CONTRIBUTING.md)

## Try both themes in your browser

1. Clone this repository or download and extract the complete project.
2. Open the top-level [index.html](index.html) from your local copy. Select a theme in the gallery. GitHub's file viewer shows the HTML source.
3. Select **Timer**, choose **5 s**, then select **Home**. Select **Fold** and wait five seconds.
4. Tap the animation to return to the folded panel. Select **Expand** to restore the controls or **All themes** to switch designs.

The preview runs offline without Python, keyboard drivers, firmware or a USB connection. The clock and battery use sample values. Audio and alarm controls have no effect on your device.

## Before you build

- **Timer behavior.** Folding the panel starts the countdown. Typing does not restart it. The delay and panel position may reset after a power cycle.
- **Required files.** [Blackhat](l99-blackhat/docs/BUILD.md) uses the original V2.3 archive. [Frostline](l99-frostline/README.md) also requires the R1 theme archive. Supply your own compatible files. Firmware archives and updater executables are excluded from this repository.
- **Hardware testing.** One L99 owner tested the main Frostline R2 controls. Blackhat has only been tested offline. Running an unsigned updater can erase settings or leave the display unusable. Recovery has not been tested.

## Add a theme

Create a top-level folder named `l99-<name>`. Include a README, previews, build instructions and a summary of what you tested. The [contributing guide](CONTRIBUTING.md) explains how to add a gallery card and reuse the shared player.

This is an independent community project. AULA and other third-party names and materials belong to their respective owners. The project has not adopted a redistribution license.
