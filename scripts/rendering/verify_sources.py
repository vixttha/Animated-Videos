from __future__ import annotations
import sys

import argparse
import hashlib
import json
from pathlib import Path
from typing import Mapping

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.rendering.render_job_contract import EXPECTED_SOURCE_DOCUMENTS, load_job, validate_job


def git_blob_sha1(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def verify_sources(source_root: Path, expected: Mapping[str, str] = EXPECTED_SOURCE_DOCUMENTS) -> dict:
    raw_root = Path(source_root)
    if raw_root.is_symlink():
        raise ValueError("film source root must not be a symlink")
    root = raw_root.resolve()
    if not root.is_dir():
        raise ValueError("film source root must be a real directory")
    verified = []
    for relative, expected_sha in expected.items():
        path = root / relative
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"missing or unsafe canonical film source: {relative}")
        actual = git_blob_sha1(path.read_bytes())
        if actual != expected_sha:
            raise ValueError(f"canonical film source blob mismatch: {relative}")
        verified.append({"path": relative, "blob_sha": actual})
    return {"valid": True, "source_document_count": len(verified), "source_documents": verified}


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify the exact pinned AV-0001 source-document blobs.")
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--job", type=Path, default=None)
    args = parser.parse_args()
    if args.job:
        validate_job(load_job(args.job))
    result = verify_sources(args.source_root)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
