# Coruscant Stories Community Project

A community mod for *Star Wars: Knights of the Old Republic* that brings Coruscant to the English Steam edition. Explore the Jedi Temple and fly a swoop through the city.

## Download for Windows

Choose **Player.zip** in **Releases**. Extract **Player.zip** to a new folder. Keep **Mod** and **Data** next to **Setup.exe**. The executable alone cannot install the mod. Use a clean English Steam copy of KotOR I, version 1.0.3.0. Back up your saves and close the game. A separate Python installation and the optional launcher are not required.

The [executable in this repository](bin/Setup.exe) is a byte-for-byte copy of the one in **Player.zip**. The game itself is not included. The target platforms are Windows 10 and 11 x64.

## What the program does

- [Win32 interface](CSCP/installer/setup.pyw) and [window controls](CSCP/installer/win_view.py)
- [Installation engine](CSCP/installer/engine.py), [resource merging](CSCP/installer/merge.py), [package reader](CSCP/installer/folder_data.py) and [input inventory](CSCP/docs/inputs.tsv)
- [32-bit OpenGL library](CSCP/runtime/) and [library checksums](CSCP/docs/RUNTIME.md)
- [Credits and ported content](CSCP/CREDITS.txt) and [component sources](CSCP/LICENSES/SOURCES.txt)

Setup writes the mod files and keeps recovery data in the game directory. A removal test restored all 260 original files, including the test save. Three logs and three transaction plans remained under .coruscant-stories. Recovery after an interrupted installation restored the original test tree.

## Check this file

| File | SHA-256 |
| --- | --- |
| Setup.exe | `3092f33077e4e62e2251d897abfb016a2f7165d2936b4a0d9e58d39d5bead17d` |
| Player.zip | `22ef7429bc62e598bff87175aff32853ed753ae3c37c9b6d34c04f751ed08bae` |

[All release checksums](RELEASE-SHA256.txt) · [Executable checksums](bin/SHA256SUMS.txt) · [Source and usage](CSCP/README.md) · [Build instructions](CSCP/BUILD_EN.md) · [Modified bootloader](CSCP/startup/)

Run these commands from a checkout of this release to verify the executable without starting it. The optional code comparison requires CPython 3.12.

```powershell
Get-FileHash .\bin\Setup.exe -Algorithm SHA256
py -3.12 -I verify_python.py CSCP bin/Setup.exe
```

The check requires this exact executable hash before reading the embedded Python code. It compiles and compares the entry point and twelve project modules. It does not execute the program. It does not compare the entire native executable against an independent rebuild.

For an independent build use CPython 3.12.10 x64, MSVC 14.52.37025, Windows SDK 10.0.26100.0 and PyInstaller 6.22.3. The build rechecks the modified bootloader against a normalized hash. A match for the complete executable requires identical bytes, including build metadata. Check the SHA-256 of your result separately.

## Repeat the Windows build

Use the full repository at this tag. Follow the [build guide](CSCP/BUILD_EN.md) through the virtual environment and bootloader steps. Use that environment's Python for the next command. Run from the repository root with a new output directory outside this checkout.

```powershell
& $py -B rebuild_check.py --out ../CSCP-independent
```

[rebuild_check.py](rebuild_check.py) runs the existing build entry point with `PYTHONHASHSEED=0` and `SOURCE_DATE_EPOCH=1798107873`, the PE timestamp observed in this release. It compares all bytes of the resulting Setup.exe, including timestamps, to the hash-checked copy under bin. To compare an existing independent build, use `python rebuild_check.py --compare path/to/Setup.exe`. Exit code 0 means every byte matched. The comparison never rewrites either executable.

The original build record gives the following hashes for the x64 bootloader before packaging. The raw hashes can differ between compiler runs. The shared normalized hash excludes only the COFF timestamp, PE checksum and first debug timestamp.

| Check | SHA-256 |
| --- | --- |
| Original CSCP bootloader | `6e4ea745c7fea45b091065583825bad18da69f54d1c3fed60b5abc009f5fdd9e` |
| Normalized bootloader | `4502f7e6b507e58e5cf2f7b8ff5cb265ace4acf6b90aec928708f7382b855cdd` |

## Licensing

Copyright (c) 2026 Mikhail Volkov. The [MIT license](LICENSE) covers the original project code. [Artwork permissions](CSCP/LICENSES/CSCP-ASSETS.txt), [third-party notices](CSCP/LICENSES/NOTICES.txt) and the [PyInstaller license and exception](CSCP/startup/COPYING.txt) apply separately. No rights in game assets are granted under MIT.

[Microsoft component terms](CSCP/LICENSES/Native.txt). Before using or redistributing the Microsoft components, you must agree to the applicable terms. If you do not agree, do not use or redistribute those components.

This is an unofficial, free project by um.vision. It is independent of the publishers and rights holders. Contact [jenkeee on Deadly Stream](https://deadlystream.com/profile/85106-jenkeee/) for permissions.
