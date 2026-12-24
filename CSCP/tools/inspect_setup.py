"""Inspect a Setup EXE or the root Setup.exe of a Player ZIP without running it.

Reads the unsigned one-file PyInstaller CArchive format used by Windows-02.
A missing entry or an unknown package does not establish a Win32-only build.
"""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import struct
import zipfile
import zlib


MAGIC = b"MEI\014\013\012\013\016"
COOKIE = struct.Struct("!8sIIII64s")
ENTRY = struct.Struct("!IIIIBc")
MAX_SIZE = 256 << 20
ARCH = {0x014C: "x86", 0x8664: "x64", 0xAA64: "ARM64"}
EVIDENCE = {
    "Qt": ("PySide6/Qt6Core.dll", "PySide6/Qt6Gui.dll", "PySide6/Qt6Widgets.dll"),
    "PySide6": ("PySide6/pyside6.abi3.dll", "PySide6/QtWidgets.pyd"),
    "Shiboken6": ("shiboken6/shiboken6.abi3.dll", "shiboken6/Shiboken.pyd"),
    "Python": ("python312.dll", "python3.dll"),
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read_setup(path, player=False):
    if player or path.suffix.casefold() == ".zip":
        with zipfile.ZipFile(path) as archive:
            entries = [e for e in archive.infolist() if e.filename.casefold() == "setup.exe"]
            require(len(entries) == 1 and entries[0].orig_filename == "Setup.exe",
                    "Expected exactly one root Setup.exe")
            entry = entries[0]
            require(stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG)
                    and entry.file_size <= MAX_SIZE, "Unsupported Setup.exe ZIP entry")
            data = archive.read(entry)
            require(len(data) == entry.file_size, "Invalid Setup.exe length")
            return data
    with path.open("rb") as stream:
        data = stream.read(MAX_SIZE + 1)
    require(len(data) <= MAX_SIZE, "Setup exceeds the inspection size limit")
    return data


def architecture(data):
    require(len(data) >= 64 and data[:2] == b"MZ", "Missing DOS header")
    pe = struct.unpack_from("<I", data, 60)[0]
    require(64 <= pe <= len(data) - 24 and data[pe:pe + 4] == b"PE\0\0",
            "Invalid PE header")
    machine = struct.unpack_from("<H", data, pe + 4)[0]
    return ARCH.get(machine, f"unknown-0x{machine:04x}")


def libraries(data):
    """Return checked DLL/PYD rows, or None for unsupported packaging."""
    end = len(data) - COOKIE.size
    if end < 0 or data[end:end + 8] != MAGIC:
        return None
    _, size, toc, length, _, _ = COOKIE.unpack_from(data, end)
    base = len(data) - size
    cursor = base + toc
    require(base >= 0 and length > 0 and cursor + length == end, "Invalid CArchive bounds")
    seen = set()
    rows = []
    total = 0
    while cursor < end:
        require(end - cursor >= ENTRY.size and len(seen) < 10000, "Invalid entry table")
        span, offset, packed, size, compressed, kind = ENTRY.unpack_from(data, cursor)
        require(ENTRY.size < span <= min(65536, end - cursor) and offset + packed <= toc
                and compressed in (0, 1), "Invalid entry bounds")
        raw = data[cursor + ENTRY.size:cursor + span].rstrip(b"\0")
        cursor += span
        name = raw.decode("utf-8").replace("\\", "/")
        require(name.isprintable() and ":" not in name
                and all(part not in ("", ".", "..") for part in name.split("/"))
                and name[0] not in "=+-@" and name.casefold() not in seen,
                "Invalid or duplicate archive name")
        seen.add(name.casefold())
        if not name.casefold().endswith((".dll", ".pyd")):
            continue
        total += size
        require(kind == b"b" and size <= 64 << 20 and total <= MAX_SIZE,
                "Unsupported binary entry")
        blob = data[base + offset:base + offset + packed]
        if compressed:
            decoder = zlib.decompressobj()
            blob = decoder.decompress(blob, size + 1)
            require(decoder.eof and not decoder.unused_data, "Invalid compressed binary")
        require(len(blob) == size, "Incorrect binary length")
        rows.append((name, architecture(blob), size, hashlib.sha256(blob).hexdigest()))
    return sorted(rows)


def inspect(data):
    result = {
        "setup_sha256": hashlib.sha256(data).hexdigest(),
        "setup_bytes": len(data),
        "architecture": architecture(data),
        "packaging": "unknown",
        "library_evidence": None,
        "scope": "Bundled PE files only. Missing evidence does not establish a Win32-only build.",
    }
    rows = libraries(data)
    if rows is not None:
        names = {row[0].casefold() for row in rows}
        result.update(
            packaging="PyInstaller CArchive",
            dll_count=sum(name.endswith(".dll") for name in names),
            pyd_count=sum(name.endswith(".pyd") for name in names),
            library_evidence={lib: [p for p in paths if p.casefold() in names]
                              for lib, paths in EVIDENCE.items()},
        )
    return result, rows


def main(args=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path, help="Setup EXE or Player ZIP")
    cli.add_argument("--compare-player", type=Path, metavar="ZIP",
                     help="Require a byte-for-byte match with Setup.exe in ZIP")
    cli.add_argument("--inventory", type=Path, metavar="FILE.tsv",
                     help="Create a new TSV of bundled DLL/PYD SHA-256 values")
    options = cli.parse_args(args)
    report = {}
    try:
        data = read_setup(options.input)
        report, rows = inspect(data)
        if options.compare_player:
            other = read_setup(options.compare_player, player=True)
            report["player_setup_sha256"] = hashlib.sha256(other).hexdigest()
            report["player_setup_identical"] = data == other
            require(data == other, "Player Setup.exe differs")
        if options.inventory:
            require(rows is not None, "Unsupported inventory format")
            with options.inventory.open("x", encoding="utf-8", newline="") as stream:
                stream.write("archive_path\tarchitecture\tbytes\tsha256\n")
                for row in rows:
                    stream.write("\t".join(map(str, row)) + "\n")
    except (ValueError, OSError, RuntimeError, EOFError, zipfile.BadZipFile,
            zlib.error, struct.error) as error:
        report["error"] = error.strerror if isinstance(error, OSError) else str(error)
    print(json.dumps(report, sort_keys=True))
    return int("error" in report)


if __name__ == "__main__":
    raise SystemExit(main())
