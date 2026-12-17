from __future__ import annotations

import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.rendering.verify_sources import git_blob_sha1, verify_sources


class VerifySourcesTests(unittest.TestCase):
    def test_git_blob_hash_matches_git_object_format(self):
        data = b"source specification"
        expected = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\\0" + data).hexdigest()
        self.assertEqual(git_blob_sha1(data), expected)

    def test_verifies_exact_pinned_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            data = b"README contents"
            (root / "README.md").write_bytes(data)
            result = verify_sources(root, {"README.md": git_blob_sha1(data)})
            self.assertTrue(result["valid"])
            self.assertEqual(result["source_document_count"], 1)

    def test_rejects_changed_source_and_symlink(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            path = root / "README.md"
            path.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "blob mismatch"):
                verify_sources(root, {"README.md": "0" * 40})
            path.unlink()
            target = root / "outside"
            target.write_bytes(b"not source")
            path.symlink_to(target)
            with self.assertRaisesRegex(ValueError, "unsafe"):
                verify_sources(root, {"README.md": git_blob_sha1(b"not source")})


if __name__ == "__main__":
    unittest.main()
