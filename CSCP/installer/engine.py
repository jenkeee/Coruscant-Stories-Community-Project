"""Player-side planning, transaction journal and recovery. No Workbench imports."""

from setup_language import tr
from steam_k1 import is_backup
import os

os.environ["PYKOTOR_SKIP_MDL_PATCH"] = "1"
import ctypes
import contextlib
import hashlib
import json
import shutil
import stat
import struct
import uuid
from folder_data import FolderData
from pathlib import Path
from merge import Conflict, Mapping, ORDER, check, digest, materialize, tlk

STATE = ".coruscant-stories"
RECEIPT = "receipt.json"
JOURNAL = "pending.json"
END = "modules/end_m01aa.mod"


def sha(path):
    if not path.exists():
        return None
    check(
        path.is_file() and path.stat().st_nlink == 1,
        f"Expected an independent regular file: {path.name}",
    )
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def safe(root, key):
    path = root
    for part in key.split("/"):
        check(
            part not in ("", ".", "..") and not any(c in part for c in "\\:"),
            "Path outside the game",
        )
        path = path / part
        if os.path.lexists(path):
            check(
                not getattr(path.lstat(), "st_file_attributes", 0)
                & stat.FILE_ATTRIBUTE_REPARSE_POINT,
                f"Link or junction: {path}",
            )
    return path


def file_json(path):
    if not path.exists():
        return None
    return json.loads(path.read_bytes())


def atomic(path, data):
    temp = path.with_name(path.name + ".part")
    with temp.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp, path)


def encode(value):
    return json.dumps(value, ensure_ascii=False, indent=1).encode()


def closed(root):
    # Check only the chosen executable, not an independent testing copy.
    if os.name != "nt":
        return
    import ctypes.wintypes as wt

    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateFileW.restype = wt.HANDLE
    k.CreateFileW.argtypes = [
        wt.LPCWSTR,
        wt.DWORD,
        wt.DWORD,
        wt.LPVOID,
        wt.DWORD,
        wt.DWORD,
        wt.HANDLE,
    ]
    h = k.CreateFileW(str(root / "swkotor.exe"), 0x40000000, 7, None, 3, 0, None)
    check(
        h != ctypes.c_void_p(-1).value,
        "Close KOTOR and check write access to the game executable.",
    )
    k.CloseHandle(wt.HANDLE(h))


@contextlib.contextmanager
def exclusive(root):
    """Prevent competing operations on the same game directory."""
    import ctypes.wintypes as wt

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateMutexW.restype = wt.HANDLE
    kernel.CreateMutexW.argtypes = [wt.LPVOID, wt.BOOL, wt.LPCWSTR]
    key = digest(str(root.resolve()).casefold().encode())
    mutex = kernel.CreateMutexW(None, False, "Local\\CSSetup_" + key)
    error = ctypes.get_last_error()
    check(
        mutex, "Could not lock this installation"
    )
    try:
        check(
            error != 183,
            "Another installer is already running here",
        )
        yield
    finally:
        kernel.CloseHandle(wt.HANDLE(mutex))


def directory(root, targets):
    """Fingerprint foreign resource providers as well as managed paths."""
    result = {}
    for dirname in ("override", "modules", "rims"):
        folder = safe(root, dirname)
        if not folder.exists():
            continue
        for p in sorted(folder.iterdir()):
            name = dirname + "/" + p.name.lower()
            safe(root, name)
            if p.is_dir():
                check(
                    not any(p.rglob("*.*")),
                    f"Nested resources: {p.name}",
                )
                continue
            if name in targets:
                continue
            if p.suffix.lower() in (".txt", ".log", ".md", ".jpg", ".png", ".bak"):
                continue
            result[name] = sha(p)
    return result


def entries(data):
    check(
        len(data) >= 160 and data[:8] == b"MOD V1.0",
        "Unknown MOD format",
    )
    count, lang, keypos, respos = struct.unpack_from("<4I", data, 16)
    check(
        keypos == 160
        and not lang
        and respos == 160 + 24 * count
        and respos + 8 * count <= len(data),
        "Unsupported MOD directory",
    )
    items = {}
    for i in range(count):
        raw = data[160 + 24 * i : 184 + 24 * i]
        name, index, kind, unused = struct.unpack("<16sIHH", raw)
        check(index == i, "Nonstandard MOD indices")
        off, size = struct.unpack_from("<II", data, respos + i * 8)
        key = (name.rstrip(b"\0").decode("ascii").lower(), kind)
        check(
            key not in items and off >= respos + count * 8 and off + size <= len(data),
            "Corrupt MOD",
        )
        items[key] = (raw, data[off : off + size])
    return items


def assemble(header, items):
    count = len(items)
    head = bytearray(header[:160])
    struct.pack_into("<I", head, 16, count)
    struct.pack_into("<I", head, 24, 160)
    struct.pack_into("<I", head, 28, 160 + 24 * count)
    offsets = bytearray()
    position = 160 + count * 32
    parts = []
    for i, (key, data) in enumerate(items.values()):
        head.extend(key[:16] + struct.pack("<I", i) + key[20:])
        offsets.extend(struct.pack("<II", position, len(data)))
        position += len(data)
        parts.append(data)
    return b"".join([head, offsets, *parts])


def merge_end(profile, stock, prior):
    old = entries(prior)
    new = entries(stock)
    for k, (key, data) in new.items():
        name = profile[k]
        if name == digest(data):
            continue
        if k in old:
            check(
                digest(old[k][1]) in (name, digest(data)),
                f"Prologue conflict: {k[0]} (MOD)",
            )
        elif name:
            raise Conflict("Prologue: missing " + k[0])
        old[k] = (key, data)
    result = assemble(prior, old)
    check(
        {key: blob for key, (_, blob) in entries(result).items()}
        == {key: blob for key, (_, blob) in old.items()},
        "Prologue resource changed",
    )
    return result


class Package:
    def __init__(self, root, catalog_sha, catalog_bytes):
        self.data = FolderData(root, catalog_sha, catalog_bytes)
        self.m = self.data.profile()
        check(self.m["release"] == 4, "Expected data release 4.")
        self.files = set(self.m["files"])
        self.members = {
            item[0] for mod in self.m["members"].values() for item in mod["items"]
        }

    def select_mode(self, mode):
        variant = self.m["modes"][mode]
        self.m.update(variant)
        key = "override/c03_start4.ncs"
        self.m["recipes"][key] = {"blob": variant["files"][key]}

    def module(self, root, name, mapping, prior):
        spec = self.m["members"][name]
        header = self.data.read(spec["header"])
        parts = {}
        originals = {}
        modified = False
        for i, (member, h, recipe) in enumerate(spec["items"]):
            raw = header[160 + i * 24 : 184 + i * 24]
            key = (
                raw[:16].rstrip(b"\0").decode("ascii").lower(),
                struct.unpack_from("<H", raw, 20)[0],
            )
            data = materialize(root, self.data, recipe)
            check(digest(data) == h, member)
            new = mapping.update(name + "/" + member, data)
            modified |= new != data
            parts[key] = (raw, new)
            if name == END:
                originals[key] = self.m["endar"].get(member)
        result = assemble(header, parts)
        if not modified:
            check(digest(result) == self.m["files"][name], name)
        if name == END and prior is not None and prior != result:
            result = merge_end(originals, result, prior)
        return result

    def resource(self, root, name, mapping):
        if mapping.origin is not None and name in self.m["compact"]:
            variant = self.m["compact"][name]
            data = self.data.read(variant["blob"])
            check(digest(data) == variant["blob"], name)
            return mapping.update(name, data)
        data = materialize(root, self.data, self.m["recipes"][name])
        check(digest(data) == self.m["files"][name], name)
        return mapping.update(name, data)


def profile_delta(pkg, receipt, before, state):
    """Apply only the resources allowed for a recognized installation."""
    script, dll = "override/c03_start4.ncs", "opengl32.dll"
    m, mode = pkg.m, receipt["mode"]
    migration = (receipt["release"], m["release"]) == (2, 3)
    check(migration or receipt["release"] == m["release"], "Invalid data release")
    if migration:
        prior = m["rc4"][mode]
        expected = {dll: prior["dll"], script: prior["script"]}
    else:
        prior = m["modes"][mode]
        expected = {k: prior["files"][k] for k in (dll, script)}
    expected_build = prior["build"]
    parent = m.get("bridge_parent")
    if parent and m["release"] == 4 and receipt["build"] != expected_build:
        # Only the catalog-pinned parent has the same layout except for this MDX.
        room = "override/cora01r0.mdx"
        expected_build = parent["builds"][mode]
        check(receipt["before"][room] is None, "Cannot change a shared resource: " + room)
        expected[room] = parent["sha256"]
    check(receipt["build"] == expected_build and
          all(before[k] == v for k, v in expected.items()), "Invalid profile")
    if migration:
        check(receipt["before"][dll] is None, "Cannot change a shared resource: " + dll)
    check(receipt["before"][script] is None or
          sha(safe(state, "original/" + script)) == receipt["before"][script],
          "Missing original backup")
    result = {}
    for key in expected:
        target = m["files"][key]
        if before[key] != target:
            data = pkg.data.read(target)
            check(digest(data) == target, "Invalid profile resource: " + key)
            result[key] = data
    return result


class Plan:
    def __init__(self, package, root, log=lambda msg: None, stop=lambda: False):
        self.pkg = package
        self.root = Path(root).resolve(strict=True)
        self.log = log
        self.stop = stop
        self.state = safe(self.root, STATE)
        self.plan = {}
        self.result = {}
        self.changes = []
        self.entries = []
        self.space = 0
        self.module_sizes = {}
        self.backup = 0
        self.mapping = None
        self.message = ""
        self.previous = None
        self.preview = None

    def poll(self):
        check(not self.stop(), "Cancelled")

    def snapshot(self):
        return {k: sha(safe(self.root, k)) for k in sorted(self.pkg.files)}

    def base_data(self, k):
        if self.previous:
            if self.previous["before"][k] is None:
                return None
            if self.previous["before"][k] != self.before[k]:
                p = safe(self.state, "original/" + k)
                check(
                    sha(p) == self.previous["before"][k],
                    "Damaged backup: " + k,
                )
                return p.read_bytes()
        if self.before[k] is None:
            return None
        return (self.root / k).read_bytes()

    def check_root(self):
        r = self.root
        check(not is_backup(r), "Select the game installation, not a backup.")
        check(
            (r / "swkotor.exe").is_file() and (r / "chitin.key").is_file(),
            "Select the KOTOR I folder containing swkotor.exe",
        )
        check(
            not (r / ".cs-runtime").exists(),
            "This is a Workbench installation. Use its own receipt.",
        )
        for key in ("dialog.tlk", "override", "modules", STATE):
            dst = safe(r, key)
            check(
                not dst.exists() or os.access(dst, os.W_OK),
                "No write access: " + key,
            )
        check(
            not (r / "dialogf.tlk").exists(),
            "Profiles with dialogF.tlk are unsupported",
        )
        closed(r)
        check(os.access(r, os.W_OK), "No write access")
        for key in (
            "swkotor.exe",
            "chitin.key",
            "patch.erf",
            "rims/global.rim",
            "data/2da.bif",
            "Modules/end_m01aa.rim",
            "Modules/end_m01aa_s.rim",
            "streamsounds/pl_swoopidlelp.wav",
        ):
            check(
                sha(safe(r, key)) == self.pkg.m["base"][key],
                "Unsupported version: " + key,
            )

    def prepare(self, action="install", mode=None):
        check(action in ("install", "remove"), "Invalid operation")
        self.action = action
        check(not self.pkg.data.root.is_relative_to(self.root)
              and not self.root.is_relative_to(self.pkg.data.root),
              "Extract Setup into a separate folder outside the game.")
        if action == "install":
            self.log("Checking the mod files…")
            self.pkg.data.verify(self.poll)
        self.log(
            "Checking Steam K1 and shared resources"
        )
        self.check_root()
        check(
            not safe(self.state, JOURNAL).exists(),
            "Recovery required",
        )
        self.previous = file_json(safe(self.state, RECEIPT))
        if "modes" in self.pkg.m:
            previous = self.previous or {}
            check(previous.get("release") != 1, "Remove RC1 with its original wizard, then run this installer again.")
            current = previous.get("mode", "Normal")
            check(current in self.pkg.m["modes"], "Invalid mode")
            self.pkg.select_mode(current if action == "remove" else mode or current)
        self.before = self.snapshot()
        self.foreign = directory(self.root, self.pkg.files)
        self.poll()
        if not self.previous:
            check(
                not safe(self.state, "original").exists(),
                "Unrecognized backup. Installation stopped.",
            )
        if self.previous:
            receipt = self.previous
            check(
                receipt["root"] == str(self.root)
                and set(receipt["after"]) == set(receipt["before"]) == self.pkg.files,
                "Wrong receipt or incompatible update",
            )
            diff = [k for k in self.before if self.before[k] != receipt["after"][k]]
            if action == "install" and receipt["release"] == 3 and self.pkg.m["release"] == 4:
                from review_bridge import inspect_preview
                self.preview = inspect_preview(self.root, self.pkg.m, receipt, self.before)
                if self.preview:
                    # Plan against RC5; Check must not perform the restore.
                    self.before = receipt["after"].copy()
                    diff = []
            check(
                not diff,
                "Files changed since installation: "
                + ", ".join(diff[:3])
                + ". Restore those files with the tool that changed them, then retry. Keep the installation receipt and backups.",
            )
            if (
                action == "install"
                and receipt["build"] == self.pkg.m["build"]
                and receipt["release"] == self.pkg.m["release"]
            ):
                self.message = "This version is already installed. No files need to be written."
                return self
            check(
                receipt["foreign"] == self.foreign,
                "The mod list changed after installation. Automatic removal or update may break dependencies.",
            )
            if action == "remove":
                self.result = receipt["before"]
                for k, h in self.result.items():
                    if h is not None and h != self.before[k]:
                        check(
                            sha(safe(self.state, "original/" + k)) == h,
                            "Damaged backup: " + k,
                        )
                return self.finish()
            if receipt["release"] == 3 and self.pkg.m["release"] == 4:
                # Replay all recipes from the backed-up originals; preserve mapped IDs.
                previous_builds = {'Easy': 'f94cdc34f8d3a035f8c941c612e8eb953531adde6dd5ca31e2041460c931c2e6', 'Normal': 'e08a287ffc19a9491a4a8a62a3069f7360ec1eb2a8e8d576b354a5d39d99e711'}
                check(receipt["build"] == previous_builds[receipt["mode"]], "Unknown RC5 build")
            elif receipt["release"] in (2, 3, 4) and "modes" in self.pkg.m:
                self.plan.update(profile_delta(self.pkg, receipt, self.before, self.state))
                self.ids = receipt["ids"]
                self.result = self.before | {k: self.pkg.m["files"][k] for k in self.plan}
                return self.finish()
            check(
                receipt["release"] < self.pkg.m["release"],
                "Cannot downgrade or replace a build with the same release number",
            )
        else:
            check(
                action != "remove",
                "No installed version with a receipt",
            )
        # Case-insensitive MOD/Override conflicts, including indirect consumers.
        for k in self.foreign:
            name = Path(k).name
            if k.startswith("override/"):
                if name.endswith((".tga", ".tpc")):
                    alternate = Path(name).stem + (
                        ".tpc" if name.endswith(".tga") else ".tga"
                    )
                    check(
                        "override/" + alternate not in self.pkg.files
                        and alternate not in self.pkg.members,
                        "Texture conflict: " + name,
                    )
                check(
                    name not in self.pkg.members,
                    "Override shadows " + name,
                )
                check(
                    not name.endswith(".2da"),
                    "Unsupported external table: "
                    + name,
                )
                check(
                    name not in ("k_ai_master.ncs", "nwscript.nss"),
                    "Script conflict: " + name,
                )
            if k.endswith(".mod"):
                data = (self.root / k).read_bytes()
                from pykotor.resource.type import ResourceType

                for ref, kind in entries(data):
                    key = ref + "." + ResourceType.from_id(kind).extension
                    check(
                        "override/" + key not in self.pkg.files,
                        "MOD shadowed: " + key,
                    )
        for k, h in self.before.items():
            p = self.previous["before"][k] if self.previous else h
            if p and not k.endswith((".tlk", ".2da")) and k != END:
                check(
                    p == self.pkg.m["files"][k],
                    "Foreign or modified resource: "
                    + k,
                )
        self.log(
            "Checking rows, IDs and references"
        )
        text = self.base_data("dialog.tlk")
        check(text is not None, "Missing dialog.tlk")
        text, refs = tlk(self.pkg.m, self.pkg.data, text)
        self.plan["dialog.tlk"] = text
        icon = "override/i_whoami.tga"
        self.mapping = Mapping(self.pkg.m, refs, self.base_data(icon) is not None)
        for name in ORDER:
            self.poll()
            k = "override/" + name + ".2da"
            self.plan[k] = self.mapping.table(self.root, name, self.base_data(k))
        self.entries = self.mapping.log
        self.ids = {
            "tables": self.mapping.ids,
            "strrefs": refs,
            "speed": self.mapping.speed_name,
        }
        if self.previous:
            check(
                json.loads(json.dumps(self.ids)) == self.previous["ids"],
                "This update would change IDs in saved games",
            )
        self.result = {k: digest(b) for k, b in self.plan.items()}
        for name in self.pkg.m["members"]:
            self.poll()
            data = self.pkg.module(
                self.root,
                name,
                self.mapping,
                self.base_data(name) if name == END else None,
            )
            self.result[name] = digest(data)
            self.module_sizes[name] = len(data)
            if name == END:
                self.plan[name] = data
        for k, recipe in self.pkg.m["recipes"].items():
            self.poll()
            if "source" in recipe or k.endswith((".ncs", ".uti", ".utd", ".utp")):
                self.plan[k] = self.pkg.resource(self.root, k, self.mapping)
                self.result[k] = digest(self.plan[k])
            else:
                self.result[k] = self.pkg.m["files"][k]
        check(
            self.result.keys() == self.pkg.files,
            "Incomplete build",
        )
        for k, h in self.result.items():
            original = self.previous["before"][k] if self.previous else self.before[k]
            if original and not k.endswith((".tlk", ".2da")) and k != END:
                check(
                    h == original,
                    "Cannot change a shared resource: "
                    + k,
                )
        return self.finish()

    def finish(self):
        self.changes = sorted(
            k for k in self.result if self.before[k] != self.result[k]
        )
        self.backup = sum(
            (self.root / k).stat().st_size for k in self.changes if self.before[k]
        )
        # _apply writes the entire stage before it starts replacing files.
        # Count actual rebuilt MOD sizes even for modules not retained in memory.
        staged = 0
        for k in self.changes:
            if self.result[k] is None:
                continue
            if self.action == "remove":
                staged += (self.state / "original" / k).stat().st_size
            elif k in self.plan:
                staged += len(self.plan[k])
            elif k in self.module_sizes:
                staged += self.module_sizes[k]
            else:
                blob = self.pkg.m["recipes"][k]["blob"]
                staged += self.pkg.data.size(blob)
        # Reserve extra space for metadata, allocation units and journals.
        self.space = self.backup * (1 if self.previous else 2) + staged + 64 * 1024**2
        check(
            shutil.disk_usage(self.root).free >= self.space,
            "Not enough disk space for installation and backup",
        )
        self.message = (
            "Remove"
            if self.action == "remove"
            else (
                "Update"
                if self.previous
                else "Install"
            )
        )
        return self

    def stage(self, work, k):
        if self.result[k] is None:
            return
        if self.action == "remove":
            data = (self.state / "original" / k).read_bytes()
        elif k in self.plan:
            data = self.plan[k]
        elif k in self.pkg.m["members"]:
            data = self.pkg.module(self.root, k, self.mapping, None)
        else:
            data = self.pkg.resource(self.root, k, self.mapping)
        check(
            digest(data) == self.result[k],
            "Checksum mismatch: " + k,
        )
        p = work / "new" / k
        p.parent.mkdir(parents=True, exist_ok=True)
        atomic(p, data)

    def apply(self, hook=lambda i: None):
        # Recheck after the confirmation screen, before any preview restore.
        if self.action == "install":
            self.pkg.data.verify(self.poll)
        with exclusive(self.root):
            self._apply(hook)

    def _apply(self, hook):
        if not self.changes and not self.result:
            return
        self.check_root()
        if self.preview:
            from review_bridge import restore_preview
            check(self.foreign == directory(self.root, self.pkg.files), "Other mods changed. Check again.")
            check(file_json(safe(self.state, RECEIPT)) == self.previous, "Receipt changed. Check again.")
            self.poll()
            self.log("Restoring the verified Workbench preview to RC5 before updating...")
            restore_preview(self)
        check(
            self.before == self.snapshot()
            and self.foreign == directory(self.root, self.pkg.files),
            "Game files changed. Check again.",
        )
        self.poll()
        check(
            shutil.disk_usage(self.root).free >= self.space,
            "Not enough disk space for installation and backup",
        )
        self.state.mkdir(exist_ok=True)
        check(
            not self.state.is_symlink()
            and file_json(safe(self.state, RECEIPT)) == self.previous,
            "Receipt changed",
        )
        work = self.state / ("txn-" + uuid.uuid4().hex)
        work.mkdir()
        (work / "old").mkdir()
        old = self.previous["before"] if self.previous else self.before
        record = dict(
            root=str(self.root),
            build=self.pkg.m["build"],
            release=self.pkg.m["release"],
            mode=self.pkg.m.get("mode"),
            before=old,
            after=self.result,
            ids=getattr(self, "ids", {}),
            foreign=self.foreign,
        )
        journal = dict(
            work=work.name,
            keys=self.changes,
            before=self.before,
            after=self.result,
            previous=self.previous,
            override=(self.root / "override").exists(),
            action=self.action,
            root=str(self.root),
        )
        pending = self.state / JOURNAL
        receipt = self.state / RECEIPT
        try:
            self.log(
                "Preparing files and backup"
            )
            for i, k in enumerate(self.changes):
                self.poll()
                if i % 50 == 0:
                    self.log(
                        f"Prepared {i} of {len(self.changes)}"
                    )
                self.stage(work, k)
                if self.before[k]:
                    bak = work / "old" / k
                    bak.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(self.root / k, bak)
                    check(
                        sha(bak) == self.before[k],
                        "File changed: " + k,
                    )
            self.check_root()
            check(
                self.before == self.snapshot()
                and self.foreign == directory(self.root, self.pkg.files),
                "Changes detected during preparation",
            )
            self.poll()
            atomic(work / "intent", encode(journal))
            # Windows rename is exclusive: never replace another transaction.
            (work / "intent").rename(pending)
            if not self.previous:
                check(
                    not (self.state / "original").exists(),
                    "Unrecognized previous backup",
                )
                shutil.copytree(work / "old", self.state / "original")
                for k in self.changes:
                    if self.before[k]:
                        check(
                            sha(self.state / "original" / k) == self.before[k],
                            "Backup: " + k,
                        )
            if self.action != "remove":
                atomic(work / "receipt", encode(record))
            self.log("Applying verified plan")
            with (work / "events.log").open("xb", buffering=0) as log:
                for i, k in enumerate(self.changes):
                    self.poll()
                    dst = safe(self.root, k)
                    dst.parent.mkdir(exist_ok=True)
                    check(
                        sha(dst) == self.before[k],
                        "File changed: " + k,
                    )
                    log.write(f"begin {i} {k}\n".encode())
                    if self.result[k] is None:
                        dst.unlink()
                    else:
                        os.replace(work / "new" / k, dst)
                    hook(i)
                    log.write(f"end {i}\n".encode())
            self.log("Verifying installed files")
            check(
                self.snapshot() == self.result,
                "Final verification failed",
            )
            check(
                self.foreign == directory(self.root, self.pkg.files),
                "Another mod changed during installation",
            )
            if self.action == "remove":
                receipt.unlink()
            else:
                os.replace(work / "receipt", receipt)
            atomic(
                self.state / ("plan-" + work.name + ".json"),
                encode(
                    {"action": self.action, "mode": self.pkg.m.get("mode"), "files": self.changes, "rows": self.entries}
                ),
            )
            shutil.copyfile(work / "events.log", self.state / (work.name + ".log"))
            if self.action == "remove":
                (self.state / "original").rename(work / "retired")
            pending.unlink()
        except BaseException:
            if pending.exists() and file_json(pending).get("work") == work.name:
                _recover(self.root, self.pkg)
            raise
        finally:
            if not pending.exists() and work.exists():
                shutil.rmtree(work)


def recover(root, pkg):
    with exclusive(root):
        _recover(root, pkg)


def _recover(root, pkg):
    root = Path(root).resolve(strict=True)
    check(not is_backup(root), "Cannot recover a backup folder.")
    check(not (root / ".cs-runtime").exists(), "Workbench .cs-runtime")
    closed(root)
    state = safe(root, STATE)
    pending = safe(state, JOURNAL)
    j = file_json(pending)
    check(
        j
        and j["root"] == str(root)
        and j["work"].startswith("txn-")
        and len(j["work"]) == 36,
        "No matching journal",
    )
    check(
        uuid.UUID(j["work"][4:]).hex == j["work"][4:],
        "Unknown transaction",
    )
    work = safe(state, j["work"])
    check(
        work.parent == state and work.is_dir() and set(j["keys"]) <= pkg.files,
        "Invalid journal",
    )
    log = safe(work, "events.log")
    started = set()
    if log.exists():
        for line in log.read_text().splitlines():
            if line.startswith("begin "):
                started.add(line.split(" ", 2)[2])
    for k in reversed(j["keys"]):
        if k not in started:
            continue
        dst = safe(root, k)
        current = sha(dst)
        if current == j["before"][k]:
            continue
        check(
            current == j["after"][k],
            "External change preserved; review required: "
            + k,
        )
        if j["before"][k] is None:
            dst.unlink()
        else:
            backup = safe(work, "old/" + k)
            check(
                sha(backup) == j["before"][k],
                "Damaged backup: " + k,
            )
            os.replace(backup, dst)
    receipt = safe(state, RECEIPT)
    if j["previous"] is None:
        receipt.unlink(missing_ok=True)
        if (state / "original").exists():
            shutil.rmtree(safe(state, "original"))
    else:
        if (work / "retired").exists():
            (work / "retired").rename(state / "original")
        (work / "previous").write_bytes(encode(j["previous"]))
        os.replace(work / "previous", receipt)
    if (
        not j["override"]
        and not any((root / "override").glob("*"))
        and (root / "override").exists()
    ):
        (root / "override").rmdir()
    pending.unlink()
    shutil.rmtree(work)
