# Windows bootloader changes

um.vision updated the PyInstaller 6.22.3 bootloader on 24 December 2026. Each modified upstream C file carries a dated change notice. The upstream copyright notices and [bootloader license and exception](COPYING.txt) apply.

- main.c checks the Windows version before initializing Python.
- pyi_dylib_python.c reports failures while loading the bundled runtime.
- pyi_global_win32.c routes startup errors to the program dialog.
- um_start.h adds the shared Windows checks, application title and English diagnostics.

The same files are used by Setup and K1 Resolution Fix. See [README.md](README.md) for the build and verification procedure.
