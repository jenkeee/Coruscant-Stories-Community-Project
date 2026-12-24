"""Verify upstream source archives. Only --download permits network access.

The manifest pins upstream bytes, not their correspondence to shipped binaries.
No archive is extracted or executed.
"""

import argparse
import hashlib
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import urlsplit
from urllib.request import build_opener, HTTPRedirectHandler


MANIFEST = Path(__file__).resolve().parents[1] / "docs" / "upstream-sources.json"
CHUNK = 1024 * 1024


def https(url):
    address = urlsplit(url)
    if address.scheme != "https" or not address.hostname or address.username is not None:
        raise ValueError("Expected an HTTPS URL without embedded credentials")
    return url


class SecureRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return super().redirect_request(req, fp, code, msg, headers, https(newurl))


def sources(path):
    records = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(records, list) or not records:
        raise ValueError("Expected a nonempty array of source records")
    result = {}
    seen = set()
    for row in records:
        if not isinstance(row, dict) or not all(isinstance(row.get(k), str) for k in ("name", "url", "sha256")):
            raise ValueError("Expected name, url and sha256 strings")
        name, url, sha = row["name"], row["url"], row["sha256"]
        if (not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._+-]*", name) or name.endswith(".")
                or re.fullmatch(r"(?i)(?:aux|con|prn|nul|com[1-9]|lpt[1-9])", name.split(".")[0])
                or name.casefold() in seen):
            raise ValueError(f"Unsafe or duplicate filename {name!r}")
        if not re.fullmatch(r"[a-fA-F0-9]{64}", sha):
            raise ValueError(f"Invalid digest for {name}")
        seen.add(name.casefold())
        result[name] = (https(url), sha.lower())
    return result


def verify(stream, expected, output=None):
    digest = hashlib.sha256()
    while block := stream.read(CHUNK):
        digest.update(block)
        if output is not None:
            output.write(block)
    if digest.hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch (observed {digest.hexdigest()})")


def fetch(destination, url, expected):
    destination.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=destination.parent, prefix=".source-") as work:
        staging = Path(work) / "archive"
        with build_opener(SecureRedirect()).open(https(url), timeout=60) as response:
            with staging.open("xb") as output:
                verify(response, expected, output)
        # Both paths are on one filesystem. A concurrent writer always wins.
        os.link(staging, destination)


def run(directory, *, download=False, manifest=MANIFEST):
    records = sources(manifest)
    passed = 0
    for name, (url, expected) in records.items():
        path = directory / name
        try:
            if path.is_symlink() or (path.exists() and not path.is_file()):
                raise ValueError("Not a regular file")
            if path.is_file():
                with path.open("rb") as stream:
                    verify(stream, expected)
                print("OK", name)
            elif download:
                fetch(path, url, expected)
                print("DOWNLOADED AND VERIFIED", name)
            else:
                print("MISSING", name)
                continue
            passed += 1
        except (OSError, HTTPException, ValueError) as exc:
            print("FAIL", name, exc)
    print(f"Verified {passed}/{len(records)} source archives.")
    return int(passed != len(records))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Local archive directory")
    parser.add_argument("--download", action="store_true", help="Download missing archives over HTTPS (requires hard-link support, e.g. NTFS)")
    args = parser.parse_args()
    try:
        return run(args.directory, download=args.download)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Manifest error: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
