"""Small local GUI support report. Never include arbitrary paths, messages or locals."""

from setup_language import VERSION
import json
import ntpath
import os
import re
import sys
import traceback
import uuid
from datetime import datetime, timezone
from pathlib import Path

_STAGES = set(
    "startup load check scan install update remove recover apply gui callback "
    "preflight package plan verify".split()
)
_SOURCES = {
    "setup.pyw",
    "setup.py",
    "engine.py",
    "folder_data.py",
    "merge.py",
    "steam_k1.py",
    "setup_report.py",
}
_FILES = set(
    "swkotor.exe chitin.key patch.erf global.rim 2da.bif end_m01aa.rim "
    "end_m01aa_s.rim pl_swoopidlelp.wav dialog.tlk dialogf.tlk "
    "opengl32.dll coruscant-glass.bin k_hen_heartbt01.ncs end_m01aa.mod "
    "pending.json receipt.json catalog.json profile.json .cs-runtime .coruscant-stories".split()
)
_FILES.update(
    x + ".2da"
    for x in "appearance baseitems creaturespeed feat forceshields "
    "genericdoors globalcat heads placeableobjsnds placeables spells upcrystals "
    "upgrade visualeffects".split()
)


def _details(stage, exc, build):
    # Do not try to scrub arbitrary exception strings with a path regex. A DLL or
    # filesystem error may contain a username, a Steam ID, or even file contents.
    message = str(exc).casefold()
    frames = []
    for frame, line in traceback.walk_tb(exc.__traceback__):
        filename = ntpath.basename(frame.f_code.co_filename).casefold()
        frames.append([filename if filename in _SOURCES else "other", line])
    name = type(exc).__name__
    report = {
        "setup": VERSION,
        "utc": datetime.now(timezone.utc).isoformat(),
        "stage": stage if stage in _STAGES else "unknown",
        "build": build
        if build and len(build) in (12, 64) and re.fullmatch(r"[a-fA-F0-9]+", build)
        else None,
        "error": name
        if name in {"Conflict", "TclError", "BadZipFile", "error"}
        or type(exc).__module__ == "builtins"
        else "OtherError",
        "resources": sorted(f for f in _FILES if f in message),
        "trace": frames[-20:],
        "python": list(sys.version_info[:3]),
    }
    for key in ("errno", "winerror"):
        value = getattr(exc, key, None)
        if type(value) is int:
            report[key] = value
    if sys.platform == "win32":
        report["windows"] = list(sys.getwindowsversion()[:3])
    return report


def save_error(
    stage: str,
    exc: BaseException,
    *,
    game: Path | None,
    build: str | None,
    mode: str | None = None,
) -> Path | None:
    """Save a new report outside the known game root. Fail silently on I/O errors."""
    try:
        details = _details(stage, exc, build)
        if mode in ("Easy", "Normal"):
            details["mode"] = mode
        payload = json.dumps(details, indent=2).encode("utf-8")
        root = game.resolve() if game is not None else None
        for key in ("LOCALAPPDATA", "TEMP", "TMP", "TMPDIR"):
            try:
                base = Path(os.environ.get(key, ""))
                if (
                    not base.is_absolute()
                    or base.drive.startswith("\\\\")
                    or not base.is_dir()
                ):
                    continue
                dest = base / "Coruscant-Stories" / "Diagnostics"
                if root is not None and dest.resolve().is_relative_to(root):
                    continue
                dest.mkdir(parents=True, exist_ok=True)
                dest = dest.resolve(strict=True)
                if root is not None and dest.is_relative_to(root):
                    continue
                file = dest / f"setup-{uuid.uuid4().hex}.json"
                with file.open("xb") as out:
                    out.write(payload)
                return file
            except (OSError, ValueError, RuntimeError):
                continue
    except Exception:
        # Diagnostic failures must never replace the actual error in the GUI.
        pass
    return None
