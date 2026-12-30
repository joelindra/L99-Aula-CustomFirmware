# Frostline | AULA L99 display | R2 LAB

This experimental package modifies the AULA L99 V2.3 display updater. The original display executable and the modified executable are unsigned. Running the updater can overwrite display memory, erase media or settings, or leave the display unusable. Keep Windows security protections enabled.

One L99 owner confirmed the home screen, folding and expanding the panel, the default lake animation and the return tap with the original Frostline R2 release. This English guide replaces the earlier package notes. The display executable has the same SHA-256 digest. Recovery, other hardware revisions and every timer setting have not been verified on a device.

## Panel controls

| Control | Expected behavior |
| --- | --- |
| Home | Tap the center arrow above volume down, mute, volume up and alarm. The four controls keep their original commands. |
| Fold | The panel slides away over eight frames at 50 ms each. The lower buttons ignore taps during the transition. |
| Folded | A 32-frame Anonre banner replaces the audio controls. Tap the arrow or banner to expand. The ten home shortcuts keep their original mappings. |
| Expand | Eight frames at 50 ms each return to the open panel. If a transition stalls while touch still works, tap the clock area at the top to return home. |
| TIMER | Choose Off, 5, 10, 15, 30, 60, 120 or 300 seconds. The value 000 means Off. Tap Back to home and fold the panel to start. The default is 10 seconds. |
| Full screen | The lake animation uses 32 frames at 100 ms per frame. The first tap returns to the folded panel and starts a new countdown. |

Frame intervals are design targets. Actual playback timing has not been measured on the L99. Preview images use sample clock and battery values.

## Limitations

- The countdown runs while the panel is folded. Typing does not reset it. The keyboard's built-in screensaver remains independent.
- The lake scene is embedded. Uploading a GIF through the driver does not replace it. The original Motion controls remain available.
- Leaving a submenu returns to the open home screen. The theme adds no permanent storage. Panel position and delay may reset after a power cycle.
- Home icons are static. Frostline V3 desktop features, including PC sensors, extra volume sliders and profiles, are separate. The theme primarily targets English. The timer page uses English in both language modes.
- The five additional pages use RAM locations 0x380 through 0x385. Their interaction with every controller revision is unknown. A matching V2.3 label alone does not establish compatibility.

## Offline checks

The generator reads the package back and checks the executable outside the display data, CRC32 using two implementations, record boundaries and touch areas. It compares the 50-frame sequence after LT compression pixel by pixel and preserves all 134 original R1 animation frames. The checks do not execute the firmware or read the physical chip.

## Hardware testing precautions

1. Use a compatible spare unit with a known recovery route. Save your original archive, configuration and media separately. The original archive does not contain a backup of your current settings.
2. The required V2.3 ZIP has SHA-256 d603381874776c6b3dc7d81319e7fbcd075fbb94c1dc774d055833ae29f186c4. This package targets the display. Do not load it into the keyboard controller updater or install R1 first.
3. Extract the package into a separate folder. Compare the EXE digest from Get-FileHash with the accompanying .sha256 file. The digest establishes file identity only.
4. Before writing, stop if the updater does not recognize the device or reports a warning. AULA's official procedure at https://aulastar.com/faq/818.html covers vendor firmware. This project is independent.
5. Once writing starts, keep USB and power connected and leave the updater open until it reports completion. If it reports an error, record the last message and contact AULA support. Restoring stock firmware depends on the device still being able to enter update mode. Recovery has not been tested.

## Suggested checks on a spare unit

- Check startup, both language settings, all ten icons, brightness and the alarm. Begin audio tests at a low volume.
- Fold and expand the panel 20 times. Check the edges of the arrow, banner and timer button. Check that touching the four hidden control positions never sends an audio or alarm command.
- Time each preset. Verify that the first wake tap does not alter the volume. Check interactions with alarms, the stock screensaver, connection changes and charging.
- Check the return path from submenus. Power-cycle the unit after testing and record any changes, along with the display revision.

## Format reference

Levetop UI_Editor-II V2.10, sections 6.1, 6.5, 6.14, 6.15, 10.6.8 and 10.6.9.
https://www.levetop.cn/uploadfiles/2023/10/UI_Editor-II_ENG_V2.10.pdf

The manual describes generic widgets. Device-specific behavior still requires testing on the L99.
