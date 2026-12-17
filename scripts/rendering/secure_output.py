from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any


class SecureOutputError(ValueError):
    pass


def _run(command: list[str], *, capture: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(command, check=True, text=True, stdout=subprocess.PIPE if capture else None, stderr=subprocess.PIPE if capture else None)


def validate_identity(identity_file: Path, *, age_keygen_bin: str = "age-keygen") -> str:
    identity_file = Path(identity_file)
    if identity_file.is_symlink() or not identity_file.is_file():
        raise SecureOutputError("owner encryption identity file is missing or unsafe")
    if os.name != "nt" and identity_file.stat().st_mode & 0o077:
        raise SecureOutputError("owner encryption identity file permissions must be 0600 or stricter")
    try:
        result = _run([age_keygen_bin, "-y", str(identity_file)])
    except (OSError, subprocess.CalledProcessError) as exc:
        raise SecureOutputError("owner encryption identity is invalid") from exc
    recipient = result.stdout.strip().splitlines()[-1] if result.stdout.strip() else ""
    if not recipient.startswith("age1") or not re.fullmatch(r"age1[0-9a-z]+", recipient):
        raise SecureOutputError("age-keygen did not return a valid recipient")
    return recipient


def encrypt_file(source: Path, destination: Path, recipient: str, *, age_bin: str = "age") -> dict[str, Any]:
    source = Path(source)
    destination = Path(destination)
    if source.is_symlink() or not source.is_file():
        raise SecureOutputError("plaintext source must be a regular non-symlink file")
    if not recipient.startswith("age1") or not re.fullmatch(r"age1[0-9a-z]+", recipient):
        raise SecureOutputError("invalid age recipient")
    destination.parent.mkdir(parents=True, exist_ok=True)
    if source.resolve() == destination.resolve():
        raise SecureOutputError("encrypted destination must differ from plaintext source")
    try:
        _run([age_bin, "-r", recipient, "-o", str(destination), str(source)])
    except (OSError, subprocess.CalledProcessError) as exc:
        destination.unlink(missing_ok=True)
        raise SecureOutputError("age encryption failed") from exc
    header = destination.read_bytes()[:64]
    if not header.startswith(b"age-encryption.org/v1"):
        destination.unlink(missing_ok=True)
        raise SecureOutputError("encrypted output does not contain an age file header")
    return {
        "encrypted": True,
        "file_name": destination.name,
        "size_bytes": destination.stat().st_size,
        "sha256": _sha256(destination),
    }


def decrypt_file(source: Path, destination: Path, identity_file: Path, *, age_bin: str = "age") -> dict[str, Any]:
    source = Path(source)
    destination = Path(destination)
    if source.is_symlink() or not source.is_file():
        raise SecureOutputError("ciphertext source must be a regular non-symlink file")
    if not source.read_bytes().startswith(b"age-encryption.org/v1"):
        raise SecureOutputError("source is not an age ciphertext")
    destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        _run([age_bin, "-d", "-i", str(identity_file), "-o", str(destination), str(source)])
    except (OSError, subprocess.CalledProcessError) as exc:
        destination.unlink(missing_ok=True)
        raise SecureOutputError("age decryption failed") from exc
    return {"decrypted": True, "size_bytes": destination.stat().st_size, "sha256": _sha256(destination)}


def _sha256(path: Path) -> str:
    import hashlib
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _validate_sanitized_json(path: Path) -> None:
    if path.stat().st_size > 2 * 1024 * 1024:
        raise SecureOutputError("sanitized report exceeds 2 MiB")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SecureOutputError("sanitized report is not valid JSON") from exc
    forbidden_keys = {"path", "source_path", "file_path", "output_dir", "identity", "secret", "plaintext", "content"}
    def walk(item):
        if isinstance(item, dict):
            for key, child in item.items():
                if key.lower() in forbidden_keys:
                    raise SecureOutputError(f"sanitized report contains forbidden field: {key}")
                walk(child)
        elif isinstance(item, list):
            for child in item:
                walk(child)
        elif isinstance(item, str):
            if item.startswith(("/", "\\\\")) or re.match(r"^[A-Za-z]:[\\/]", item):
                raise SecureOutputError("sanitized report contains a local path")
    walk(value)


def assert_ciphertext_only(upload_root: Path) -> dict[str, int]:
    root = Path(upload_root)
    if root.is_symlink() or not root.is_dir():
        raise SecureOutputError("upload root must be a real directory")
    encrypted = 0
    reports = 0
    for path in root.rglob("*"):
        if path.is_symlink():
            raise SecureOutputError("upload tree must not contain symlinks")
        if not path.is_file():
            continue
        if path.suffix == ".age":
            if not path.read_bytes().startswith(b"age-encryption.org/v1"):
                raise SecureOutputError(f"ciphertext file has invalid age header: {path.name}")
            encrypted += 1
        elif path.suffix == ".json":
            _validate_sanitized_json(path)
            reports += 1
        else:
            raise SecureOutputError(f"plaintext or unsupported artifact is prohibited: {path.name}")
    return {"encrypted_files": encrypted, "sanitized_reports": reports}
