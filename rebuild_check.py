"""Rebuild into a fresh output folder, then compare every byte with the published EXE."""
import argparse
import hashlib
import os
from pathlib import Path
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PROJECT = 'CSCP'
PROGRAM = 'Setup.exe'
EXPECTED = '3092f33077e4e62e2251d897abfb016a2f7165d2936b4a0d9e58d39d5bead17d'
EPOCH = '1798107873'


def compare(reference, candidate):
    original = reference.read_bytes()
    if hashlib.sha256(original).hexdigest() != EXPECTED:
        raise ValueError('Reference EXE mismatch. Check the release tag and bin directory.')
    binary = candidate.read_bytes()
    print('Reference SHA-256:', EXPECTED)
    print('Rebuild   SHA-256:', hashlib.sha256(binary).hexdigest())
    if binary != original:
        first = next((i for i, (x, y) in enumerate(zip(original, binary)) if x != y),
                     min(len(original), len(binary)))
        print('DIFFERENT. First differing byte offset:', first)
        print('File sizes:', len(original), len(binary))
        return 1
    print('IDENTICAL. All', len(original), 'bytes match the published executable.')
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--out', type=Path, help='Build in a new directory outside the checkout')
    mode.add_argument('--compare', type=Path, help='Check an already rebuilt executable')
    args = parser.parse_args()
    original = ROOT / 'bin' / PROGRAM
    if args.compare:
        if original.samefile(args.compare):
            parser.error('Choose the independent rebuild, not the repository copy')
        return compare(original, args.compare)
    if os.name != 'nt' or sys.version_info[:3] != (3, 12, 10) or struct.calcsize('P') != 8:
        parser.error('Build with CPython 3.12.10 x64 on Windows using the prepared project environment')
    folder = args.out.resolve()
    if folder.exists() or folder.is_relative_to(ROOT):
        parser.error('Use a new output directory outside this repository')
    if PROJECT == 'CSCP':
        command = ['installer/freeze.py', str(folder)]
        target = folder / 'dist' / PROGRAM
    else:
        command = ['build_onefile.py', '--branding', 'assets', '--out', str(folder)]
        target = folder / 'candidate' / PROGRAM
    env = dict(os.environ, SOURCE_DATE_EPOCH=EPOCH, PYTHONHASHSEED='0',
               PYTHONDONTWRITEBYTECODE='1', PYTHONNOUSERSITE='1', PYTHONUTF8='1')
    env.pop('PYTHONPATH', None)
    env.pop('PYTHONHOME', None)
    subprocess.run([sys.executable, '-B', *command], cwd=ROOT / PROJECT, env=env, check=True)
    return compare(original, target)


if __name__ == '__main__':
    sys.exit(main())
