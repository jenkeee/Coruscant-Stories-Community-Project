"""Read-only validation of the unpacked Data and Mod directories."""
import argparse
from pathlib import Path
from folder_data import FolderData
from stamp import CATALOG_BYTES, CATALOG_SHA


def verify(root):
    data = FolderData(root, CATALOG_SHA, CATALOG_BYTES)
    profile = data.profile()
    data.verify()
    if (profile['release'] != 4 or len(data.files) != 660 or len(profile['files']) != 742
            or set(profile['modes']) != {'Easy','Normal'}):
        raise ValueError('Unexpected data profile')
    print('Verified', len(data.files), 'mod files plus catalog and profile')
    for mode, value in profile['modes'].items():
        print(mode,len(value['files']),value['build'])


if __name__ == '__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('folder',type=Path)
    verify(args.parse_args().folder)
