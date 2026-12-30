# Local build inputs

[← Theme gallery](../README.md) · [Blackhat build guide](../l99-blackhat/docs/BUILD.md) · [Frostline build guide](../l99-frostline/README.md)

You can run the browser preview and unit tests without firmware. To build a display package, place the required ZIP archives in the top-level `inputs/` folder. Both generators read the archives directly.

| Original archive | Blackhat | Frostline |
| --- | :---: | :---: |
| `L99-Keyboard-Reset-Firmware-Update-V2.3.zip` | Required | Required |
| `L99-Frostline-Anonre-V23-EXPERIMENTAL.zip` | — | Required |

## Verify your files

From the repository root, run the following PowerShell command.

```powershell
Get-ChildItem -Path .\inputs\*.zip -File | Get-FileHash -Algorithm SHA256
```

| Archive | Expected SHA-256 |
| --- | --- |
| AULA V2.3 | `d603381874776c6b3dc7d81319e7fbcd075fbb94c1dc774d055833ae29f186c4` |
| Frostline R1 | `49ca8a5094b8208479b74d5d3a3412766eb9bb19e818eecd47e9c2a825772409` |

Other packages labeled V2.3 may contain different files. Keep the original filenames and ZIP contents intact. The separate keyboard controller reset utility is not an input for either build. The R1 archive is only needed during the Frostline build. You do not need to install R1 on the keyboard.

Only this README belongs in Git under `inputs/`. Keep backups of the archives outside the repository.
