"""Verify matching Windows x64 bootloader sources and reference build."""
import hashlib
import json
import struct
import sys


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(data):
    # Exclude only the COFF timestamp, optional-header checksum and first
    # debug-directory timestamp. Locate the latter through the PE section table.
    def word(pos):
        return struct.unpack_from('<H', data, pos)[0]

    def dword(pos):
        return struct.unpack_from('<I', data, pos)[0]

    if len(data) < 1024 or data[:2] != b'MZ':
        raise ValueError('Invalid loader header')
    pe = dword(60)
    if pe + 264 > len(data) or data[pe:pe+4] != b'PE\x00\x00' or word(pe + 4) != 0x8664:
        raise ValueError('Expected an AMD64 PE image')
    opt = pe + 24
    count, width = word(pe + 6), word(pe + 20)
    if word(opt) != 0x20b or not 1 <= count <= 96 or width < 168 or dword(opt+108) <= 6:
        raise ValueError('Invalid PE32+ optional header')
    rva, size = struct.unpack_from('<II', data, opt + 112 + 6 * 8)
    sections = opt + width
    if sections + 40 * count > len(data) or not rva or size < 28 or size % 28:
        raise ValueError('Expected a complete debug directory')
    matches = []
    for pos in range(sections, sections + count * 40, 40):
        va, raw_size, ptr = struct.unpack_from('<III', data, pos + 12)
        if va <= rva and rva + size <= va + raw_size and ptr + raw_size <= len(data):
            matches.append(ptr + rva - va)
    if len(matches) != 1 or matches[0] < sections + count * 40:
        raise ValueError('Invalid debug-directory location')
    b = bytearray(data)
    for offset in (pe + 8, opt + 64, matches[0] + 4):
        b[offset:offset+4] = bytes(4)
    return sha(b)


def verify(loader, root):
    lock=json.loads((root/'lock.json').read_bytes())
    for name,pin in lock['sources'].items():
        if sha((root/name).read_bytes().replace(b'\r\n',b'\n')) != pin:
            raise ValueError('Unreviewed loader input: '+name)
    import PyInstaller
    if PyInstaller.__version__ != lock['version'] or sys.platform!='win32' or sys.maxsize<2**32:
        raise ValueError('Expected PyInstaller 6.22.3 Windows x64')
    if canonical(loader.read_bytes()) != lock['normalized_sha256']:
        raise ValueError('Unapproved loader. See startup/README.md')
