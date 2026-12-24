"""Typed K1 deltas. Only CS-owned consumers are rewritten."""

from setup_language import tr
import hashlib
import struct
import bsdiff4
from pykotor.resource.formats.twoda import read_2da, bytes_2da
from pykotor.resource.formats.gff import read_gff, bytes_gff


class Conflict(Exception):
    pass


def check(ok, message):
    if not ok:
        raise Conflict(str(message))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def segment(root, loc):
    name, offset, length = loc
    with (root / name).open("rb") as f:
        f.seek(offset)
        b = f.read(length)
    check(len(b) == length, name)
    return b


def materialize(root, archive, recipe):
    if "blob" in recipe:
        return archive.read(recipe["blob"])
    original = segment(root, recipe["source"])
    check(
        digest(original) == recipe["base"],
        "Modified game resource: " + recipe["source"][0],
    )
    if "diff" in recipe:
        return bsdiff4.patch(original, archive.read(recipe["diff"]))
    return original


def tlk(profile, archive, data):
    error = "A compatible English K1 dialog.tlk is required"
    check(data[:8] == b"TLK V3.0", error)
    lang, count, start = struct.unpack_from("<III", data, 8)
    check(
        lang == 0
        and count >= 49265
        and start == 20 + count * 40
        and start <= len(data),
        error,
    )
    delta = profile["tlk"]
    if digest(data) == profile["base"]["dialog.tlk"]:
        out = bsdiff4.patch(data, archive.read(delta["diff"]))
        check(digest(out) == profile["files"]["dialog.tlk"], error)
        return out, [49265, 49266]

    def signature(rec, pool):
        pos, size = struct.unpack_from("<II", rec, 28)
        check(not size or pos + size <= len(pool), error)
        return rec[:28] + rec[32:] + bytes(pool[pos : pos + size])

    pool = memoryview(data)[start:]
    lookup = {}
    for i in range(count):
        rec = data[20 + i * 40 : 60 + i * 40]
        sig = signature(rec, pool)
        if i >= 49265:
            lookup.setdefault(sig, i)
    added = bytearray()
    extra = bytearray()
    ids = []
    for rec in struct.iter_unpack("40s", bytes.fromhex(delta["records"])):
        entry = bytearray(rec[0])
        pos, size = struct.unpack_from("<II", entry, 28)
        text = bytes.fromhex(delta["text"])[pos - 3423826 : pos - 3423826 + size]
        struct.pack_into("<I", entry, 28, 0)
        sig = signature(bytes(entry), text)
        if sig not in lookup:
            lookup[sig] = count + len(added) // 40
            struct.pack_into("<I", entry, 28, len(pool) + len(extra))
            added.extend(entry)
            extra.extend(text)
        ids.append(lookup[sig])
    out = (
        data[:12]
        + struct.pack("<II", count + len(added) // 40, start + len(added))
        + data[20:start]
        + added
        + data[start:]
        + extra
    )
    return out, ids


# Limits for this profile, not a claim about all Odyssey releases.
LIMITS = dict(
    feat=255,
    heads=254,
    placeables=255,
    genericdoors=255,
    upgrade=31,
    spells=255,
    forceshields=255,
    baseitems=255,
    placeableobjsnds=255,
    creaturespeed=255,
    appearance=32767,
    globalcat=32767,
    upcrystals=255,
    visualeffects=32767,
)
ORDER = (
    "feat",
    "heads",
    "creaturespeed",
    "placeableobjsnds",
    "genericdoors",
    "placeables",
    "globalcat",
    "forceshields",
    "spells",
    "upgrade",
    "upcrystals",
    "baseitems",
    "appearance",
    "visualeffects",
)


def row(table, i):
    return {col: table.get_cell(i, col) for col in table.get_headers()}


def same_prefix(before, after):
    if (
        before.get_headers() != after.get_headers()
        or before.get_height() > after.get_height()
    ):
        return False
    n = before.get_height()
    return before.get_labels() == after.get_labels()[:n] and all(
        before.get_column(c) == after.get_column(c)[:n] for c in before.get_headers()
    )


class Mapping:
    def __init__(self, profile, refs, owned_icon):
        self.profile = profile
        self.refs = refs
        self.owned_icon = owned_icon
        self.ids = {}
        self.log = []
        self.origin = None
        self.speed_name = "CSWNORM"

    def index(self, kind, old):
        if kind == "origin":
            check(
                self.origin is not None,
                "Missing appearance block origin",
            )
            return self.origin
        return self.ids.get(kind, {}).get(old, old)

    def dependencies(self, name, cells):
        rules = {
            "appearance": {"normalhead": "heads", "backuphead": "heads"},
            "baseitems": {"reqfeat0": "feat"},
            "genericdoors": {"soundapptype": "placeableobjsnds"},
        }
        for col, target in rules.get(name, {}).items():
            if cells[col].isdecimal():
                cells[col] = str(self.index(target, int(cells[col])))
        if name == "appearance" and cells.get("moverate") == "CSWNORM":
            cells["moverate"] = self.speed_name
        if name == "feat" and cells["label"] == "WHO_AM_I":
            cells["name"], cells["description"] = map(str, self.refs)

    def table(self, root, name, prior):
        spec = self.profile["tables"][name]
        original = segment(root, spec["loc"])
        check(
            digest(original) == spec["hash"],
            name + ": changed base table",
        )
        base = read_2da(original)
        error = name + ".2da: "
        if prior is not None:
            check(
                prior.startswith(b"2DA V2.b"),
                error + "V2.b format required",
            )
            table = read_2da(prior)
            check(
                same_prefix(base, table),
                error
                + "base rows or schema changed",
            )
        else:
            table = base
        start = table.get_height()
        check(
            start <= LIMITS[name] + 1,
            error + "ID range exceeded",
        )
        labels = set(table.get_labels())
        check(len(labels) == start, error + "duplicate RowLabel")
        self.ids[name] = {}
        # Preserve the ordinal layout in the reference profile. Empty spacers
        # are synthesized, not shipped. Never fill an existing row.
        stock = start == spec["count"]
        fixed = name == "appearance"

        def add(i, label, cells):
            check(
                i <= LIMITS[name],
                error + "no valid ID for " + str(i),
            )
            check(
                label not in labels,
                error + "row label already used: " + label,
            )
            labels.add(label)
            table.add_row(label, cells)

        known = {}
        if not fixed:
            for j in range(spec["count"], start):
                known.setdefault(tuple(row(table, j).values()), []).append(j)
        additions = spec["rows"]
        if name == "appearance" and not stock:
            wanted = {i: dict(c) for i, l, c in additions}
            for cells in wanted.values():
                self.dependencies(name, cells)
            # The compressed formulas are bijective only over this entire block.
            ids = self.profile["compact_order"]
            lookup = {r["label"] for r in wanted.values()}
            found = [
                i
                for i in range(spec["count"], start)
                if table.get_cell(i, "label") in lookup
            ]
            if found:
                # Recognise an existing, complete CS block by content and order.
                origin = found[0]
                if len(found) == len(ids) and all(
                    j == origin + i and row(table, j) == wanted[ids[i]]
                    for i, j in enumerate(found)
                ):
                    self.origin = origin
                    for j, i in zip(found, ids):
                        self.ids[name][i] = j
                        self.log.append((name, i, j, "reuse"))
                    return prior
            collision = any(
                i < start and (row(table, i) != cells or table.get_label(i) != str(i))
                for i, cells in wanted.items()
            )
            if collision:
                check(
                    start + len(ids) <= 32768,
                    "appearance.2da: no room for the appearance block",
                )
                self.origin = start
                fixed = False
                known.clear()
                src = {i: c for i, l, c in additions}
                additions = [(i, str(start + j), src[i]) for j, i in enumerate(ids)]
        for old, label, source in additions:
            cells = dict(source)
            if name == "feat" and old != 127 and not stock:
                continue
            self.dependencies(name, cells)
            if fixed and old < start:
                check(
                    row(table, old) == cells and table.get_label(old) == label,
                    error
                    + str(old)
                    + " is reserved by appearance or swoop scripts",
                )
                target = old
            else:
                matches = known.get(tuple(cells.values()), [])
                if name == "creaturespeed":
                    names = [table.get_cell(i, "2daname").upper() for i in range(start)]
                    taken = [i for i, n in enumerate(names) if n == self.speed_name]
                    if taken and taken != matches:
                        check(
                            not matches,
                            error
                            + "ambiguous swoop speed",
                        )
                        self.speed_name = next(
                            "CSW" + str(i)
                            for i in range(1000)
                            if "CSW" + str(i) not in names
                        )
                        cells["2daname"] = self.speed_name
                if name == "feat" and not self.owned_icon:
                    matches = []
                if name == "visualeffects":
                    matches = [j for j in matches if table.get_label(j) == label]
                if name == "globalcat":
                    same = [
                        i
                        for i in range(start)
                        if table.get_cell(i, "name").casefold()
                        == cells["name"].casefold()
                    ]
                    check(
                        not same or (same == matches and self.owned_icon),
                        error
                        + "foreign variable "
                        + cells["name"],
                    )
                if name in ("upcrystals", "upgrade"):
                    same = [
                        i
                        for i in range(start)
                        if table.get_cell(i, "template").lower()
                        == cells["template"].lower()
                    ]
                    check(
                        not same or same == matches,
                        error
                        + "template conflict: "
                        + cells["template"],
                    )
                check(
                    len(matches) <= 1,
                    error
                    + "multiple matches for "
                    + label,
                )
                if matches:
                    target = matches[0]
                else:
                    if fixed or stock:
                        while table.get_height() < old:
                            idx = table.get_height()
                            add(idx, str(idx), {})
                    target = table.get_height()
                    if not stock and not fixed and name != "visualeffects":
                        label = str(target)
                    if name == "feat" and old == 127 and not stock:
                        existing = {
                            str(table.get_cell(i, "label")).lower()
                            for i in range(start)
                        }
                        constants = {
                            table.get_cell(i, "constant").lower() for i in range(start)
                        }
                        if (
                            cells["label"].lower() in existing
                            or cells["constant"].lower() in constants
                        ):
                            cells["label"] = "CS_WHO_AM_I_" + str(target)
                            cells["constant"] = "FEAT_CS_WHO_AM_I_" + str(target)
                            check(
                                cells["label"].lower() not in existing
                                and cells["constant"].lower() not in constants,
                                error + "feat name conflict",
                            )
                    add(target, label, cells)
            self.ids[name][old] = target
            self.log.append((name, old, target, "reuse" if target < start else "add"))
        if table.get_height() == start and prior is not None:
            return prior
        data = bytes(bytes_2da(table))
        reread = read_2da(data)
        check(
            same_prefix(table, reread) and table.get_height() == reread.get_height(),
            error + "write verification failed",
        )
        return data

    def update(self, path, data):
        ops = self.profile["fixups"].get(path)
        if self.origin is not None and path in self.profile["compact"]:
            ops = self.profile["compact"][path]["ops"]
        if ops:
            out = bytearray(data)
            for offset, kind, old in ops:
                check(
                    data[offset : offset + 6] == struct.pack(">BBi", 4, 3, old),
                    "NCS " + path,
                )
                struct.pack_into(">i", out, offset + 2, self.index(kind, old))
            return bytes(out)
        if not path.endswith((".utp", ".utd", ".uti", ".utc")):
            return data
        doc = read_gff(data)
        o = doc.root
        changed = False
        for field, kind, typ in (
            ("GenericType", "genericdoors", "uint8"),
            ("BaseItem", "baseitems", "int32"),
            ("Appearance_Type", "appearance", "uint16"),
            ("WalkRate", "creaturespeed", "uint8"),
        ):
            if not o.exists(field):
                continue
            old = getattr(o, "get_" + typ)(field)
            if self.index(kind, old) != old:
                getattr(o, "set_" + typ)(field, self.index(kind, old))
                changed = True
        if path.endswith(".utp"):
            old = o.get_uint32("Appearance")
            if self.index("placeables", old) != old:
                o.set_uint32("Appearance", self.index("placeables", old))
                changed = True
        if path.endswith(".uti"):
            props = o.get_list("PropertiesList")
            for prop in props or []:
                kind = {9: "feat", 57: "feat", 10: "spells", 59: "appearance"}.get(
                    prop.get_uint16("PropertyName")
                )
                old = prop.get_uint16("Subtype")
                if kind and self.index(kind, old) != old:
                    prop.set_uint16("Subtype", self.index(kind, old))
                    changed = True
                bit = prop.get_uint8("UpgradeType", 255)
                if bit != 255 and self.index("upgrade", bit) != bit:
                    prop.set_uint8("UpgradeType", self.index("upgrade", bit))
                    changed = True
            if changed and props:
                o.set_list("PropertiesList", props)
            bits = o.get_uint32("Upgrades", 0)
            mask = sum(
                1 << self.index("upgrade", i) for i in range(32) if bits & (1 << i)
            )
            if bits != mask:
                o.set_uint32("Upgrades", mask)
                changed = True
        if not changed:
            return data
        result = bytes(bytes_gff(doc))
        check(bytes(bytes_gff(read_gff(result))) == result, "GFF readback " + path)
        return result
