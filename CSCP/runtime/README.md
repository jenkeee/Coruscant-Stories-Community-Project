# Building the KotOR I game library

Open an **x86 Native Tools Command Prompt** in the CSCP source directory using MSVC 14.52.37025 and Windows SDK 10.0.26100.0. Supply a new output directory.

```bat
runtime\build.cmd C:\CSCP-out
```

The build produces a 32-bit `opengl32.dll` and does not read the game installation. The forwarding table uses public OpenGL export names. It does not contain a copy of the Windows library. The export definition in `glass.def` routes `glDisable` to `GlassDisable`.

KotOR Workbench generates `coruscant-glass.bin` for the Coruscant scene. The linker does not need it. In `Player.zip`, the library and this companion file are in `Mod/Runtime`. The file uses a little-endian `8sIII5f` layout. Its fields are the `CSGLASS1` signature, index count, index and vertex fingerprints, door coordinates X/Y/Z, cosine and sine. Use the data for the matching level.

[File sizes and reference checksums](../docs/RUNTIME.md) · [License for original code](../LICENSE)
