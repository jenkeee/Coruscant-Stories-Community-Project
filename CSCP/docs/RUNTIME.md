# OpenGL game library

The original 32-bit KotOR I client loads `opengl32.dll` from the directory containing `swkotor.exe`. Setup installs the library with `coruscant-glass.bin`. Check compatibility before installing if another program already provides a library of the same name.

The library renders the night menu and glass effects. It can restore the list of selected feats if a preview disrupts that list during manual leveling. The companion file contains geometry signatures and the door transform.

| File in Player.zip | Bytes | SHA-256 |
| --- | ---: | --- |
| Mod/Runtime/opengl32.dll | 187392 | `6bb5682e3b879504922bb56d9279fc2c2e0b7d47d55a9f8c2a192af70bf80aa8` |
| Mod/Runtime/coruscant-glass.bin | 40 | `ef4729155ecd9d7d3b9a85d3a4f8f075c2a9d7340a40e57c639d838f28c9edb4` |

NIGHT is the development name of the night menu project. 141 is a scene revision. Setup and the installation data have separate version numbers.

[Build instructions and companion file format](../runtime/README.md)
