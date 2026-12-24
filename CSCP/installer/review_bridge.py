"""Return a known Workbench preview to its own RC5 baseline before Setup writes."""
import ctypes
import os
from pathlib import Path
import uuid

from engine import RECEIPT, STATE, check, encode, file_json, safe, sha

PREVIEW = "c70a9ed322af2023ae07141aa5e99b43efe49f1f345247f6dc1cb03fe164a2e5"
PARENT = "f94cdc34f8d3a035f8c941c612e8eb953531adde6dd5ca31e2041460c931c2e6"
ERROR = ("Workbench preview files or backups have changed. Keep both backups and "
         "restore the preview in Workbench before trying Setup again.")

ORIGINALS = {
    "modules/cora01.mod": "6424521fa97d48440d47c78615b7c7af674b91c9c09f6b077de836dfb17d3c56",
    "modules/cora02.mod": "79c1aa397fdf4d7159ee468fc4b4c36b9df8452d7f62aae3a398074645fb0c00",
    "modules/cora03.mod": "65f095049905beed1dd578f3420e0535bfdd7262be78f72636c0dc86c3a443af",
    "override/c03_boss.ncs": "057eac86bd95b1022ffb826f49e8bc209eaf8a1a742be6d5b9030dc0ae739ab9",
    "override/c03_env_vfx.ncs": "23a534ed861d7ef26a86745660b0ccafa127da1ed77dd27552a43f7797a03b4f",
    "override/c03_lift.ncs": "edc2ebead183b8ef8e2b79c84f306c7bc801e3bdec10d0728e1a3edb335bce82",
    "override/c03_start4.ncs": "42446641bb119652022eae9ccd444146da9edd0b1a87c3b65a8c76ce8e50051f",
    "override/csp_enter.ncs": "c529741872c70d1d32bbca7ed1d699011ab7581272566c37fbfbdf2ea54888ea",
    "override/csw_dismount.dlg": "66b952bdbfefcdcd91b8435ac1d318eaa0c7ec2b41d6b441a29b00a3dc44090e"
}

def file_identity(path, *, directory=False):
    """Return the same volume/index identity as the retained Windows transport."""
    if os.name != 'nt':
        value = Path(path).stat()
        return f'{value.st_dev:x}:{value.st_ino:x}'
    from ctypes import wintypes

    class Information(ctypes.Structure):
        _fields_ = [('attributes', wintypes.DWORD), ('created', wintypes.FILETIME),
                    ('accessed', wintypes.FILETIME), ('written', wintypes.FILETIME),
                    ('volume', wintypes.DWORD), ('size_high', wintypes.DWORD),
                    ('size_low', wintypes.DWORD), ('links', wintypes.DWORD),
                    ('index_high', wintypes.DWORD), ('index_low', wintypes.DWORD)]

    api = ctypes.WinDLL('kernel32', use_last_error=True)
    api.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                               ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    api.CreateFileW.restype = wintypes.HANDLE
    api.GetFileInformationByHandle.argtypes = [wintypes.HANDLE, ctypes.POINTER(Information)]
    api.CloseHandle.argtypes = [wintypes.HANDLE]
    flags = 0x00200000 | (0x02000000 if directory else 0)
    handle = api.CreateFileW(str(Path(path).absolute()), 0x80, 7, None, 3, flags, None)
    if handle == ctypes.c_void_p(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        value = Information()
        if not api.GetFileInformationByHandle(handle, ctypes.byref(value)):
            raise ctypes.WinError(ctypes.get_last_error())
        if value.attributes & 1024:
            raise ValueError('NATIVE_INSTALL_REPARSE')
        return f'{value.volume:08x}:{value.index_high:08x}{value.index_low:08x}'
    finally:
        api.CloseHandle(handle)



def review_home(root):
    return safe(root.parent, "WB-RC5-" + root.name)


def matches(path, pin, identity):
    return sha(path) == pin and file_identity(path) == identity


def inspect_preview(root, profile, receipt, actual):
    home = review_home(root)
    journal = safe(home, "review.json")
    if not journal.exists():
        return None
    state = file_json(journal)
    if state.get("phase") not in ("active", "restoring"):
        return None
    if state.get("game_id") != file_identity(root, directory=True):
        return None  # An older folder with the same name is not this installation.
    check(state.get("version") == PREVIEW and state.get("before") == ORIGINALS, ERROR)
    easy = profile["modes"]["Easy"]
    check(easy["build"] == PREVIEW and receipt["mode"] == "Easy"
          and receipt["build"] == PARENT and receipt["release"] == 3, ERROR)
    check(receipt["after"] == (easy["files"] | ORIGINALS), ERROR)
    check(state.get("protected") == {
        STATE + "/" + RECEIPT: sha(safe(root, STATE + "/" + RECEIPT)),
        "swkotor.exe": sha(safe(root, "swkotor.exe")),
    }, ERROR)
    check(all(actual[k] == v for k, v in easy["files"].items() if k not in ORIGINALS), ERROR)
    for k, old in ORIGINALS.items():
        check(receipt["before"][k] is None, ERROR)
        held = safe(home, "held/" + k)
        retired = safe(home, "retired/" + k)
        live = safe(root, k)
        if state["phase"] == "active":
            check(held.exists() and live.exists() and not retired.exists(), ERROR)
        check(matches(held if held.exists() else live, old, state["before_ids"][k]), ERROR)
        if held.exists():
            check(live.exists() != retired.exists(), ERROR)
        else:
            check(retired.exists(), ERROR)
        check(matches(retired if retired.exists() else live,
                      easy["files"][k], state["after_ids"][k]), ERROR)
    return state


def write_phase(path, state, phase):
    temp = path.with_name(uuid.uuid4().hex + ".tmp")
    with temp.open("xb") as stream:
        stream.write(encode(dict(state, phase=phase)))
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)


def restore_preview(plan):
    import msvcrt

    root = plan.root
    home = review_home(root)
    journal = safe(home, "review.json")
    lock = safe(root.parent, home.with_suffix(".lock").name + "/writer.lock")
    with lock.open("r+b") as stream:
        msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        state = inspect_preview(root, plan.pkg.m, plan.previous, plan.snapshot())
        check(state == plan.preview, ERROR)
        write_phase(journal, state, "restoring")
        for k, pin in ORIGINALS.items():
            held = safe(home, "held/" + k)
            live = safe(root, k)
            if held.exists():
                if live.exists():
                    retired = safe(home, "retired/" + k)
                    retired.parent.mkdir(exist_ok=True, parents=True)
                    check(matches(live, plan.pkg.m["modes"]["Easy"]["files"][k],
                                  state["after_ids"][k]), ERROR)
                    live.rename(retired)
                check(matches(held, pin, state["before_ids"][k]), ERROR)
                held.rename(live)
            check(matches(live, pin, state["before_ids"][k]), ERROR)
        check(plan.snapshot() == plan.previous["after"], ERROR)
        write_phase(journal, state, "restored")
