"""The catalog release this checkout names, read from the repository manifest.

A study that depends on the exact bytes of the released database calls
`require_release` and carries no copy of the version or the checksum.
"""

import hashlib
import json
from pathlib import Path

MANIFEST = Path(__file__).resolve().parent.parent / "resources/catalog/manifest.json"


def release():
    """Version of the release in the manifest and the SHA-256 of its unpacked database."""
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    return manifest["release_id"].removeprefix("tychonides-"), manifest["sqlite_sha256"]


def require_release(path):
    """Raise unless the file at path is the unpacked database of that release."""
    version, expected = release()
    with Path(path).open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != expected:
            raise ValueError(f"Requires the verified Tychonides {version} database")
    return version
