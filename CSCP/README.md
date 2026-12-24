# Coruscant Stories Community Project

Windows installer and game library for *Star Wars: Knights of the Old Republic* (KotOR I). Setup version `2.0.0-rc7+folders.3`, data revision 4.

**Players** — use `Player.zip` from the matching GitHub release. Extract the entire archive before starting `Setup.exe`. Keep `Mod` and `Data` next to it. Setup includes Python and works offline. You need your own copy of the game. The target is the unmodified English Steam edition for Windows 10 or 11 x64. K1 Resolution Fix is separate and optional.

**Developers** — use the files in this directory or the matching `CSCP-Source.zip`. [Build instructions](BUILD_EN.md) cover the installer, its bootloader, the x86 game library and replacing LGPL dependencies. Building these programs does not require the game or an existing copy of Setup.

## Code

| Files | Purpose |
| --- | --- |
| [setup.pyw](installer/setup.pyw) and [win_view.py](installer/win_view.py) | Entry point and Win32/GDI interface |
| [engine.py](installer/engine.py) and [merge.py](installer/merge.py) | Install plan, resource updates, backup, recovery and removal |
| [folder_data.py](installer/folder_data.py) and [stamp.py](installer/stamp.py) | Data catalog and file validation |
| [review_bridge.py](installer/review_bridge.py) | Recovery of a supported KotOR Workbench preview |
| [setup_report.py](installer/setup_report.py) | Local troubleshooting reports |
| [freeze.py](installer/freeze.py) and [package_rc.py](installer/package_rc.py) | Executable and player package builds |
| [startup](startup/README.md) | PyInstaller bootloader modifications |
| [runtime](runtime/README.md) | OpenGL game library and MSVC build script |
| [inspect_setup.py](tools/inspect_setup.py) and [check_release.py](tools/check_release.py) | Offline inspection of the executable and player archive |

Python code for a historical Qt test interface remains in `installer/um_ui.py`. The Win32 setup build excludes that interface, Qt, PySide6, Shiboken and Pillow.

## What Setup installs

The [input inventory](docs/inputs.tsv) lists 660 files in `Mod` and two in `Data`. The [target inventory](docs/targets.tsv) records hashes for 742 files per difficulty on a clean client. In the [module inventory](docs/module-members.tsv), `KOTOR/` denotes a local game resource. The inventories contain file descriptions and hashes. The player data and the KotOR Workbench editor are separate from this source tree.

The [32-bit game library](docs/RUNTIME.md) sits alongside `swkotor.exe`. Check for an existing `opengl32.dll` before installing. Do not overwrite another mod's library by hand.

## Credits and licensing

The [MIT license](LICENSE) covers Mikhail Volkov's original installation engine, setup and support code, build and test tools, and game library code. The [modified PyInstaller bootloader](startup/COPYING.txt), [third-party components](LICENSES/NOTICES.txt), fonts and [artwork](LICENSES/CSCP-ASSETS.txt) have separate terms. The MIT license grants no rights to the game or its assets.

[Credits and game resource attribution](CREDITS.txt) · [Component sources](LICENSES/SOURCES.txt) · [Native libraries](LICENSES/Native.txt)

This free, unofficial project is independent of the game publishers and Star Wars rights holders.

The notices refer to the layout of `Player.zip`. Its `LICENSES/CSCP-MIT.txt` is a copy of the [LICENSE](LICENSE) in this directory.
