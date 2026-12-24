# Build Coruscant Stories for Windows

Use a clean CSCP checkout or the matching `CSCP-Source.zip`. Run the following PowerShell blocks from the directory containing this file, in one **x64 Developer PowerShell** session. Work in a fresh directory, with all outputs outside the source tree. Stop on any nonzero exit code. Building the installer and the game library requires no game files.

The reference build uses CPython 3.12.10 x64, MSVC 14.52.37025, Windows SDK 10.0.26100.0 and PyInstaller 6.22.3. See [installer/requirements.txt](installer/requirements.txt) for the Python dependencies. Use Windows 10 or 11 x64. Installing packages may require network access.

## 1. Prepare the environment and bootloader

Download `pyinstaller-6.22.3.tar.gz` from the matching GitHub release. Put it in the parent directory of the CSCP source tree. The following steps overlay the [modified startup files](startup/README.md) on a fresh PyInstaller source tree and replace the windowed bootloader only in the new virtual environment.

```powershell
$ErrorActionPreference = 'Stop'
if ((Test-Path ../venv) -or (Test-Path ../pyinstaller-6.22.3)) { throw 'Use an empty workspace' }
py -3.12 -m venv ../venv
$py = (Resolve-Path ../venv/Scripts/python.exe).Path
& $py -c "import sys,struct; assert sys.version_info[:3]==(3,12,10) and struct.calcsize('P')==8"
if ($LASTEXITCODE) { throw 'Expected CPython 3.12.10 x64' }
& $py -m pip install -r installer/requirements.txt
if ($LASTEXITCODE) { throw 'Dependency installation failed' }
$hash = (Get-FileHash ../pyinstaller-6.22.3.tar.gz -Algorithm SHA256).Hash
if ($hash -ne '05eb2f5615503e72939a7224d68b4aff572c6b0438ee4a17d0a4b481f399362d') { throw 'PyInstaller hash mismatch' }
tar -xf ../pyinstaller-6.22.3.tar.gz -C ..
if ($LASTEXITCODE) { throw 'Extraction failed' }
$base = (Resolve-Path ../pyinstaller-6.22.3).Path
Copy-Item -Path 'startup/*.c','startup/*.h' -Destination "$base/bootloader/src/"
Push-Location "$base/bootloader"
try {
    & $py waf all
    if ($LASTEXITCODE) { throw 'Bootloader build failed' }
} finally {
    Pop-Location
}
$rel = 'PyInstaller/bootloader/Windows-64bit-intel/runw.exe'
Copy-Item "$base/$rel" "../venv/Lib/site-packages/$rel"
& $py -B startup/test_guard.py
if ($LASTEXITCODE) { throw 'Bootloader verification failed' }
```

A different toolchain can produce a different bootloader. If verification fails, check the compiler, the source archive, [recipe](startup/recipe.txt) and [input hashes](startup/lock.json). The installer builder verifies these inputs again.

## 2. Test and build Setup

```powershell
& $py -B -m unittest discover -s tools
if ($LASTEXITCODE) { throw 'Tools tests failed' }
& $py -B -m unittest discover -s installer -p test_package_catalog.py
if ($LASTEXITCODE) { throw 'Package tests failed' }
& $py -B installer/freeze.py ../Setup-build
if ($LASTEXITCODE) { throw 'Setup build failed' }
Get-FileHash ../Setup-build/dist/Setup.exe -Algorithm SHA256
```

The builder regenerates the interface artwork, checks the common style lock and verifies the files embedded in Setup. For pixel-identical rendering use Pillow 13.0.0 with the BASIC text layout engine as in the Windows reference. RAQM can change the rendered pixels and fail the packer’s byte comparison.

For optional Win32 view tests, run these commands in a disposable copy. The preview creates `panel.bmp` and `panel.json` in the assets folder.

```powershell
& $py -B installer/make_setup_panel.py --preview
& $py -B -m unittest discover -s installer -p test_native_view.py
```

The older Qt comparison tests are separate from the Win32 build. Qt is not a dependency of the shipped wizard.

## 3. Build the game library

Use a separate **x86 Native Tools Command Prompt** in this source directory. Use a new output directory.

```bat
runtime\build.cmd C:\CSCP-out
```

Compare the resulting DLL with the [reference hashes](docs/RUNTIME.md). The [companion file](runtime/README.md) is supplied with the game data.

## Replacing the LGPL libraries

Use a separate workspace and complete step 1 there. Download the matching `pykotor-2.3.12.tar.gz` and `bioware_kaitai_formats-0.1.0.tar.gz` to a new folder named `sources` next to the CSCP directory. Verify the originals before making changes.

```powershell
& $py -B tools/source_archives.py ../sources
if ($LASTEXITCODE) { throw 'Source check failed' }
tar -xf ../sources/pykotor-2.3.12.tar.gz -C ..
tar -xf ../sources/bioware_kaitai_formats-0.1.0.tar.gz -C ..
```

Modify the extracted source tree of either library. Retain the interfaces the installer uses. To produce a new executable with your changes, build wheels in a new directory, install both into the environment from step 1 and repeat the freeze step.

```powershell
$pkgA = '../pykotor-2.3.12'
$pkgB = '../bioware_kaitai_formats-0.1.0'
if (Test-Path ../wheels) { throw 'Use an empty wheel directory' }
& $py -m pip wheel --no-deps --wheel-dir ../wheels $pkgA $pkgB
if ($LASTEXITCODE) { throw 'Wheel build failed' }
$wheels = (Get-ChildItem ../wheels/*.whl).FullName
& $py -m pip install --no-deps --force-reinstall $wheels
if ($LASTEXITCODE) { throw 'Wheel installation failed' }
& $py -B -c "import pykotor,utility,loggerplus,bioware_kaitai_formats,pykotor.gl.native._render2d_accel"
if ($LASTEXITCODE) { throw 'Check the native extension and packages' }
& $py -B installer/freeze.py ../relinked
```

Check a distinct marker from your modified package in the resulting build. To test the replacement on a separate machine, place `Mod` and `Data` from the matching player package alongside `../relinked/dist/Setup.exe`. Run the folder check and test both difficulty settings on a disposable installation.

The matching `KSY.zip` provides the source schemas. See the README in that archive for the Kaitai Struct compiler and regeneration command. Retain the other files from the Python source distribution when replacing generated modules. See [component sources](LICENSES/SOURCES.txt) and [license notices](LICENSES/NOTICES.txt).

## Package and verify Player.zip

This step also requires the matching game data and player documentation. Place `Mod` and `Data` in `../player-stage`. Place `README_EN.txt` and `CHANGELOG.txt` in `../player-docs`. The packer reads `CREDITS.txt`, `LICENSE` and all files in `LICENSES/*.txt` from this source tree. It refuses to overwrite an existing output archive.

```powershell
& $py -B installer/verify_inputs.py ../player-stage
if ($LASTEXITCODE) { throw 'Input check failed' }
$exe = '../Setup-build/dist/Setup.exe'
& $py -B installer/package_rc.py $exe ../player-stage ../player-docs ../Player.zip
if ($LASTEXITCODE) { throw 'Package build failed' }
& $py -B tools/inspect_setup.py $exe --compare-player ../Player.zip
```

Use the setup hash from the separate build record and verify the DLL against [the reference inventory](docs/RUNTIME.md). Keep the original program in the separate build directory until all checks pass.

```powershell
$setupHash = (Get-FileHash $exe -Algorithm SHA256).Hash.ToLowerInvariant()
$dllHash = '6bb5682e3b879504922bb56d9279fc2c2e0b7d47d55a9f8c2a192af70bf80aa8'
& $py -B tools/check_release.py ../Player.zip --setup-sha256 $setupHash --dll-sha256 $dllHash
if ($LASTEXITCODE) { throw 'Player verification failed' }
```
