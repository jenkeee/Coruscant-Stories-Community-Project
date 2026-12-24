"""Offline Player.zip consistency checks. Never extract or execute the payload.

Use independently recorded Setup and game DLL digests. A pass cannot certify
ownership, complete licensing, binary provenance, or Windows runtime behavior.
"""

import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import stat
import zipfile


REPO = Path(__file__).resolve().parents[1]
SUMS = "SHA256SUMS.txt"
SETUP = "Setup.exe"
DLL = "Mod/Runtime/opengl32.dll"
CATALOG = "Data/catalog.json"
PROFILE = "Data/profile.json"
NOTICES = "LICENSES/NOTICES.txt"
PLAYER_DOCS = {"README_EN.txt", "CHANGELOG.txt"}
CREDITS = "CREDITS.txt"
HEX = re.compile(r"[a-fA-F0-9]{64}")
PRIVATE = re.compile(
    r"\binternal\b[^\r\n]{0,40}\b(?:test|candidate|review|build)\b"
    r"|\btest[ -]build\b|\bnot (?:yet )?(?:for |cleared for )(?:publication|distribution|release)\b"
    r"|\bredistribution\s+review\s+pending\b"
    '|\\b\u043f\u0440\u043e\u0435\u043a\u0442\\s+\u0434\u043b\u044f\\s+\u0441\u043e\u0433\u043b\u0430\u0441\u043e\u0432\u0430\u043d\u0438\u044f\\b'
    '|\\b\u043f\u0435\u0440\u0435\u0434\\s+\u0432\u044b\u043f\u0443\u0441\u043a\u043e\u043c\\s+\u0434\u0430\u0442\u044c\\s+\u0440\u044f\u0434\u043e\u043c\\s+\u0441\\s+Player\\b'
    '|\\b\u0441\u0441\u044b\u043b\u043a\u0438\\s+\u043d\u0430\\s+\u0431\u0443\u0434\u0443\u0449\u0438\u0439\\s+\u0440\u0435\u043b\u0438\u0437\\s+\u0435\u0449[\u0435\u0451]\\s+\u043d\u0435\\s+\u043e\u043f\u0443\u0431\u043b\u0438\u043a\u043e\u0432\u0430\u043d\u044b\\b'
    r"|\bprivate review inputs?\b|\bP0 (?:remains )?HOLD\b|\bTODO\b|\bTBD\b",
    re.IGNORECASE,
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    require(isinstance(value, str) and HEX.fullmatch(value), "Expected a SHA-256 digest")
    return value.lower()


def valid_path(name):
    require(isinstance(name, str), "Invalid path")
    for item in name.split("/"):
        if (not item or item.endswith((" ", ".")) or re.search(r'[\x00-\x1f<>:"\\|?*]', item)
                or re.fullmatch(r"(?i)(?:aux|con|prn|nul|com[1-9]|lpt[1-9])", item.split(".")[0])):
            raise ValueError(f"Unsafe path {name!r}")
    return name


def index(archive):
    seen = set()
    members = {}
    for entry in archive.infolist():
        name = valid_path(entry.orig_filename)
        require(name == entry.filename and name.casefold() not in seen, f"Duplicate or changed path {name}")
        require(stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG),
                f"Expected a regular file {name}")
        seen.add(name.casefold())
        members[name] = entry
    for name in seen:
        parts = name.split("/")
        for i in range(1, len(parts)):
            require("/".join(parts[:i]) not in seen, f"Path also used as folder {name}")
    return members


def read_table(raw):
    table = {}
    seen = set()
    for line in raw.decode("utf-8-sig").splitlines():
        sha, separator, name = line.partition("  ")
        require(separator, "Malformed checksum record")
        valid_path(name)
        require(name.casefold() not in seen, f"Duplicate checksum {name}")
        seen.add(name.casefold())
        table[name] = digest(sha)
    return table


def unique_object(items):
    result = dict(items)
    require(len(items) == len(result), "Duplicate key in JSON")
    return result


def read_stamp(root):
    # Parse only the two literal assignments. Do not import installer code.
    tree = ast.parse((root / "installer/stamp.py").read_text(encoding="utf-8-sig"))
    constants = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            key = node.targets[0].id
            if key in {"CATALOG_SHA", "CATALOG_BYTES"}:
                require(key not in constants, f"Ambiguous {key}")
                constants[key] = ast.literal_eval(node.value)
    return constants["CATALOG_BYTES"], digest(constants["CATALOG_SHA"])


def check_data(archive, members, table, root):
    require(read_stamp(root) == (members[CATALOG].file_size, table[CATALOG]),
            "Catalog does not match installer/stamp.py")
    catalog = json.loads(archive.read(CATALOG), object_pairs_hook=unique_object)
    require(catalog["format"] == 1 and catalog["release"] == 4, "Unexpected catalog version")
    declared = set()
    hashes = set()
    for row in catalog["files"]:
        path = valid_path(row["path"])
        sha = digest(row["sha256"])
        require(path.startswith("Mod/") and path not in declared and sha not in hashes,
                f"Duplicate or unexpected catalog entry {path}")
        require(table.get(path) == sha and type(row["size"]) is int and members[path].file_size == row["size"],
                f"Catalog mismatch {path}")
        declared.add(path)
        hashes.add(sha)
    require(declared == {p for p in members if p.startswith("Mod/")}, "Mod files differ from catalog")
    descriptor = catalog["profile"]
    require(digest(descriptor["sha256"]) == table[PROFILE] and
            descriptor["size"] == members[PROFILE].file_size, "Profile mismatch")
    profile = json.loads(archive.read(PROFILE), object_pairs_hook=unique_object)
    require(profile["release"] == catalog["release"] and set(profile["modes"]) == {"Easy", "Normal"},
            "Unexpected profile version or modes")
    targets = set(profile["files"])
    for mode, record in profile["modes"].items():
        require(record["mode"] == mode and set(record["files"]) == targets, f"Wrong targets in {mode}")
        require(record["files"]["opengl32.dll"] == table[DLL], f"Wrong DLL in {mode}")
    return len(declared), len(targets)


def public_issues(archive, members, root):
    errors = []
    docs = {CREDITS: root / CREDITS, "LICENSES/CSCP-MIT.txt": root / "LICENSE"}
    for path in (root / "LICENSES").iterdir():
        if path.suffix.casefold() != ".txt":
            continue
        name = "LICENSES/" + path.name
        require(name not in docs, f"Reserved release name {name}")
        docs[name] = path
    require(NOTICES in docs, f"Repository lacks {NOTICES}")
    for name, path in sorted(docs.items()):
        if not path.is_file() or path.is_symlink() or not path.read_bytes().strip():
            errors.append(f"Missing, linked or empty repository file {path.relative_to(root)}")
        elif name not in members:
            errors.append(f"Missing {name}")
        elif path.read_bytes() != archive.read(name):
            errors.append(f"Different from repository: {name}")
    for name in sorted(p for p in members if p.lower().endswith(".txt") and p != SUMS):
        if name not in docs and name not in PLAYER_DOCS:
            errors.append(f"Unexpected document {name}")
        text = archive.read(name).decode("utf-8-sig")
        if not text.strip():
            errors.append(f"Empty {name}")
        marker = PRIVATE.search(text)
        if marker:
            errors.append(f"Unreleased text in {name}: {marker.group(0)!r}")
    return errors


def verify(player, setup_sha, dll_sha, *, internal_reference=False, root=REPO):
    with zipfile.ZipFile(player) as archive:
        members = index(archive)
        required = {SETUP, DLL, SUMS, CATALOG, PROFILE, NOTICES} | PLAYER_DOCS
        require(required <= members.keys(), f"Missing required entries {sorted(required - members.keys())}")
        for path in members:
            require(path in required or path == CREDITS or path.startswith("Mod/") or
                    re.fullmatch(r"LICENSES/[^/]+\.(?i:txt)", path), f"Unexpected member {path}")
        table = read_table(archive.read(SUMS))
        require(set(table) == members.keys() - {SUMS}, "Checksum coverage mismatch")
        require(table[SETUP] == digest(setup_sha), "Unexpected Setup.exe digest")
        require(table[DLL] == digest(dll_sha), "Unexpected game DLL digest")
        for path, expected in table.items():
            with archive.open(path) as stream:
                require(hashlib.file_digest(stream, "sha256").hexdigest() == expected,
                        f"Digest mismatch {path}")
        inputs, targets = check_data(archive, members, table, root)
        issues = [] if internal_reference else public_issues(archive, members, root)
        return len(table), inputs, targets, issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("player", type=Path)
    parser.add_argument("--setup-sha256", required=True, help="Trusted digest from the Setup build")
    parser.add_argument("--dll-sha256", required=True, help="Trusted digest from the x86 DLL build")
    parser.add_argument("--internal-reference", action="store_true",
                        help="Check an earlier internal ZIP without public document checks")
    args = parser.parse_args()
    try:
        count, inputs, targets, issues = verify(args.player, args.setup_sha256, args.dll_sha256,
                                                internal_reference=args.internal_reference)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RuntimeError,
            SyntaxError, EOFError, zipfile.BadZipFile) as exc:
        parser.exit(1, f"FAIL {exc}\n")
    print(f"Verified {count} hashes, {inputs} mod inputs and {targets} targets per mode")
    if issues:
        for issue in issues:
            print("FAIL", issue)
        return 1
    if args.internal_reference:
        print("INTERNAL REFERENCE ONLY. Public document checks skipped.")
    else:
        print("Archive consistency checks passed. Rights and Windows testing require separate review.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
