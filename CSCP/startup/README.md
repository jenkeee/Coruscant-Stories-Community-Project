# PyInstaller bootloader for Windows x64

Use the [PyInstaller 6.22.3 source archive](https://pypi.org/project/pyinstaller/6.22.3/#files) from the matching release and the [build instructions](../BUILD_EN.md). The reference SHA-256 of `pyinstaller-6.22.3.tar.gz` is `05eb2f5615503e72939a7224d68b4aff572c6b0438ee4a17d0a4b481f399362d`.

## Changes by um.vision on 24 December 2026

| File | Change |
| --- | --- |
| `main.c` | Adds a Windows version check at the start of the windowed program. |
| `pyi_dylib_python.c` | Reports errors loading the embedded Python runtime. |
| `pyi_global_win32.c` | Routes Windows startup errors through the application diagnostic dialog. |
| `um_start.h` | Adds product selection by executable name, version checks and message handling. |

These bootloader changes retain the [PyInstaller license and bootloader exception](COPYING.txt).

The target systems are Windows 10 and 11 x64. On systems earlier than Windows 8.1, the loader can report an unsupported OS before starting Python if Windows loads the executable. Windows 8.1 has not been tested. All project startup messages are in English.

The loader uses the system UCRT and the package includes the Python runtime DLLs. A failure to load Python does not establish a missing external Visual C++ installation. The ordinary startup path does not offer a download.

The build runs `guard.py` to check the source inputs, recipe, PyInstaller version and the normalized SHA-256 of `runw.exe`. Only the COFF timestamp, debug timestamp and PE checksum are excluded from the normalized executable hash. See [lock.json](lock.json) for the corresponding pins.
