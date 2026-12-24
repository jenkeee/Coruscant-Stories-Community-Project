"""Read-only Steam discovery. The installer still verifies every selected game."""

import re
from pathlib import Path, PureWindowsPath


_TOKEN = re.compile(r'\s+|//[^\r\n]*|"(?:\\.|[^"\\])*"|[{}]|[^\s{}"]+')
_BACKUP = re.compile(
    'back[ _-]?up|\u043a\u043e\u043f\u0438[\u044f\u0438]|\u0440\u0435\u0437\u0435\u0440\u0432|\u0431[\u044d\u0435]\u043a\u0430\u043f|etalon|copy|(?:^|[ ._-])(?:old(?! republic)|bak|quarantine)',
    re.I,
)


def is_backup(path):
    return any(_BACKUP.search(part) for part in Path(path).parts)


def _local_root(root):
    """Reject UNC, device paths and relative names before any filesystem call."""
    return (
        not str(root).replace("/", "\\").startswith("\\\\")
        and root.is_absolute()
        and ".." not in root.parts
    )


def _read_vdf(path):
    """Valve KeyValues subset used by libraryfolders.vdf and appmanifest files."""
    data = path.read_text(encoding="utf-8-sig")
    root = {}
    stack = [root]
    key = None
    pos = 0
    while pos < len(data):
        match = _TOKEN.match(data, pos)
        if not match:
            raise ValueError("Malformed VDF")
        pos = match.end()
        token = match[0]
        if token.isspace() or token.startswith("//"):
            continue
        if token == "{":
            if key is None:
                raise ValueError("Missing VDF key")
            child = {}
            stack[-1][key] = child
            stack.append(child)
            key = None
        elif token == "}":
            if key is not None or len(stack) == 1:
                raise ValueError("Unexpected VDF brace")
            stack.pop()
        else:
            if token.startswith('"'):
                token = re.sub(r'\\(["\\])', r"\1", token[1:-1])
            if key is None:
                key = token.casefold()
                if key in stack[-1]:
                    raise ValueError("Duplicate VDF key")
            else:
                stack[-1][key] = token
                key = None
    if key is not None or len(stack) != 1:
        raise ValueError("Incomplete VDF")
    return root


def _game(apps, name):
    if (
        not isinstance(name, str)
        or not name
        or name != name.strip(" .")
        or re.search(r'[\\/:*?"<>|\x00-\x1f]', name)
        or PureWindowsPath(name).is_reserved()
        or is_backup(apps / "common" / name)
    ):
        return None
    folder = apps / "common" / name
    for path in (apps.parent, apps, folder.parent, folder):
        if path.is_symlink() or path.is_junction():
            return None
    if (folder / ".cs-runtime").exists():
        return None
    markers = ("swkotor.exe", "chitin.key", "dialog.tlk", "data/2da.bif")
    if all((folder / f).is_file() for f in markers):
        return folder
    return None


def find_k1(steam_roots) -> list[Path]:
    """Auto-select only a single match. Zero or multiple matches require Browse."""
    libraries = []
    legacy = True
    for root in steam_roots:
        root = Path(root)
        if not _local_root(root):
            continue
        libraries.append(root)
        try:
            index = _read_vdf(root / "steamapps/libraryfolders.vdf").get(
                "libraryfolders"
            )
            if not isinstance(index, dict):
                raise ValueError("Invalid library index")
            for number, item in index.items():
                if not number.isdecimal():
                    continue
                if isinstance(item, dict):
                    legacy = False
                    item = item.get("path")
                if isinstance(item, str) and _local_root(Path(item)):
                    libraries.append(Path(item))
        except FileNotFoundError:
            pass
        except (ValueError, OSError):
            legacy = False

    confirmed, guesses = {}, {}
    for root in libraries:
        apps = root / "steamapps"
        try:
            try:
                manifest = _read_vdf(apps / "appmanifest_32370.acf")
            except FileNotFoundError:
                if legacy and (game := _game(apps, "swkotor")):
                    guesses.setdefault(str(game).casefold(), game)
                continue
            legacy = False
            app = manifest.get("appstate")
            if not isinstance(app, dict) or app.get("appid") != "32370":
                continue
            if app.get("stateflags", "4") != "4":
                continue
            if game := _game(apps, app.get("installdir")):
                confirmed.setdefault(str(game).casefold(), game)
        except (ValueError, OSError):
            legacy = False
    return list((guesses if legacy else confirmed).values())
