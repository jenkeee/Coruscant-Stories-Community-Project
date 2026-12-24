// CS-MASK-FEATS-01. Review build only. Never change executable code or saves.
#include <windows.h>
#include <wincrypt.h>
#include <cstdint>
#include <cstdio>
#include <cstring>

namespace mask_feats {
using U = uint32_t;
using Feat = uint16_t;
static_assert(sizeof(void*) == 4);

bool supported() {
    if (reinterpret_cast<uintptr_t>(GetModuleHandleW(nullptr)) != 0x400000) return false;
    wchar_t file[MAX_PATH];
    DWORD len = GetModuleFileNameW(nullptr, file, MAX_PATH);
    if (!len || len >= MAX_PATH) return false;
    HCRYPTPROV provider = 0;
    HCRYPTHASH hash = 0;
    BYTE block[8192], actual[32];
    const BYTE expected[] = {
        0x34,0xe6,0xd9,0x71,0xc0,0x34,0x22,0x2a,0x41,0x79,0x95,0xd8,0xe1,0xe8,0xfd,0xd9,
        0xf8,0x78,0x17,0x95,0xc9,0xc2,0x89,0xbd,0x86,0xc4,0x99,0xa4,0x39,0xf3,0x4c,0x88};
    FILE* fp = nullptr;
    if (_wfopen_s(&fp, file, L"rb") || !fp) return false;
    bool ok = CryptAcquireContextW(&provider, nullptr, nullptr, PROV_RSA_AES, CRYPT_VERIFYCONTEXT)
        && CryptCreateHash(provider, CALG_SHA_256, 0, 0, &hash);
    size_t count;
    while (ok && (count = fread(block, 1, sizeof block, fp)) != 0)
        ok = CryptHashData(hash, block, static_cast<DWORD>(count), 0) != FALSE;
    DWORD size = sizeof actual;
    ok = ok && !ferror(fp) && CryptGetHashParam(hash, HP_HASHVAL, actual, &size, 0)
        && size == sizeof expected && !memcmp(actual, expected, size);
    fclose(fp);
    if (hash) CryptDestroyHash(hash);
    if (provider) CryptReleaseContext(provider, 0);
    return ok;
}

// K1 1.0.3.0, x86. Read only the current menu stack and the selected player.
static U word(U addr) { return *reinterpret_cast<const U*>(addr); }
static U field(U ptr, U offset) { return ptr ? word(ptr + offset) : 0; }
static bool panel(U type) {
    U gui = word(0x7a39f4);
    U list = field(gui, 0x88), count = field(gui, 0x8c);
    if (!list || count > 64 || count > field(gui, 0x90)) return false;
    for (U i=0; i<count; ++i)
        if (field(word(list+4*i), 0) == type) return true;
    return false;
}
struct Identity {
    U actor, id, stats, buffer, capacity, slots[12];
};
struct Snapshot {
    Identity owner;
    U size;
    Feat values[128];
    bool preview;
};
static thread_local Snapshot saved{};
static void reset() { saved.size = 0; saved.preview = false; }

static void observe() {
    if (!panel(0x756100)) { reset(); return; } // Character record
    const bool preview = panel(0x758f50);      // Manual level-up owner, including submenus
    U server = field(word(0x7a39fc), 4);
    U actor = field(field(server, 4), 0x3c0);
    U id = field(actor, 4);
    if (field(actor, 0) != 0x74f5f8 || (id != 0xffffffff && id != 0xfffffffe)) { reset(); return; }
    U stats = word(actor+0x2f8);
    if (field(stats, 0) != 0x751c64) { reset(); return; }
    U ptr = word(stats+0xbc), count = word(stats+0xc0), capacity = word(stats+0xc4);
    if (!ptr || !capacity || count > capacity || count > 128) { reset(); return; }
    Identity key{actor,id,stats,ptr,capacity,{}};
    memcpy(key.slots, reinterpret_cast<void*>(actor+0x220), sizeof key.slots);
    auto* data = reinterpret_cast<Feat*>(ptr);
    if (saved.size && memcmp(&key, &saved.owner, sizeof key)) reset();
    if (preview) {
        if (saved.size && !count) saved.preview = true;
        return;
    }
    if (count) {
        saved.owner = key;
        saved.size = count;
        saved.preview = false;
        memcpy(saved.values, data, count * sizeof(Feat));
        return;
    }
    if (!saved.preview || !saved.size) { reset(); return; }
    // K1 has shifted every entry left in place until only copies of the
    // last feat remain. Reject a different mutation or a newly allocated list.
    for (U i=0; i<saved.size; ++i)
        if (data[i] != saved.values[saved.size-1]) { reset(); return; }
    memcpy(data, saved.values, saved.size*sizeof(Feat));
    *reinterpret_cast<U*>(stats+0xc0) = saved.size;
    reset();
}

static void guardedFrame() {
    __try { observe(); }
    __except(GetExceptionCode() == EXCEPTION_ACCESS_VIOLATION ?
             EXCEPTION_EXECUTE_HANDLER : EXCEPTION_CONTINUE_SEARCH) { reset(); }
}
void frame() {
    static const bool enabled = supported();
    if (enabled) guardedFrame();
}
}
