from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.rendering.secure_output import (
    validate_identity, encrypt_file, decrypt_file, assert_ciphertext_only,
)


class SecureOutputTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.identity = self.root / "identity.txt"
        subprocess.run(["age-keygen", "-pq", "-o", str(self.identity)], check=True, capture_output=True, text=True)
        os.chmod(self.identity, 0o600)
        self.recipient = validate_identity(self.identity)
        self.source = self.root / "scene.blend"
        self.source.write_bytes(b"synthetic creative source test bytes" * 20)

    def tearDown(self):
        self.temp.cleanup()

    def test_encryption_round_trip_preserves_exact_bytes(self):
        encrypted = self.root / "scene.blend.age"
        decrypted = self.root / "scene-restored.blend"
        encrypt_file(self.source, encrypted, self.recipient)
        decrypt_file(encrypted, decrypted, self.identity)
        self.assertEqual(decrypted.read_bytes(), self.source.read_bytes())
        self.assertFalse(encrypted.read_bytes().startswith(b"synthetic"))

    def test_wrong_identity_cannot_decrypt(self):
        other = self.root / "other.txt"
        subprocess.run(["age-keygen", "-pq", "-o", str(other)], check=True, capture_output=True, text=True)
        encrypted = self.root / "scene.blend.age"
        encrypt_file(self.source, encrypted, self.recipient)
        with self.assertRaises(Exception):
            decrypt_file(encrypted, self.root / "bad.blend", other)

    def test_tampered_ciphertext_is_rejected(self):
        encrypted = self.root / "scene.blend.age"
        encrypt_file(self.source, encrypted, self.recipient)
        data = bytearray(encrypted.read_bytes())
        data[-1] ^= 1
        encrypted.write_bytes(data)
        with self.assertRaises(Exception):
            decrypt_file(encrypted, self.root / "bad.blend", self.identity)

    def test_public_artifact_directory_rejects_plaintext_creative_files(self):
        upload = self.root / "upload"
        upload.mkdir()
        (upload / "scene.blend").write_bytes(self.source.read_bytes())
        with self.assertRaisesRegex(ValueError, "plaintext"):
            assert_ciphertext_only(upload)

    def test_public_artifact_directory_accepts_ciphertext_and_sanitized_reports(self):
        upload = self.root / "upload"
        upload.mkdir()
        encrypted = upload / "scene.blend.age"
        encrypt_file(self.source, encrypted, self.recipient)
        (upload / "receipt.json").write_text('{"frame_count":144,"sha256":"' + "a" * 64 + '"}\n')
        result = assert_ciphertext_only(upload)
        self.assertEqual(result["encrypted_files"], 1)
        self.assertEqual(result["sanitized_reports"], 1)

    def test_missing_identity_is_a_hard_failure(self):
        with self.assertRaises(ValueError):
            validate_identity(self.root / "missing-identity.txt")


if __name__ == "__main__":
    unittest.main()
