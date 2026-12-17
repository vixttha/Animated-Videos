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
    if destination.is_symlink() or destination.exists():
        raise SecureOutputError("encrypted destination must not already exist or be a symlink")
    if source.resolve() == destination.resolve():
        raise SecureOutputError("encrypted destination must differ from plaintext source")
    try:
        _run([age_bin, "-r", recipient, "-o", str(destination), str(source)])
    except (OSError, subprocess.CalledProcessError) as exc:
        destination.unlink(missing_ok=True)
        raise SecureOutputError("age encryption failed") from exc
    with destination.open("rb") as stream:
        header = stream.read(64)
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
    validate_identity(identity_file)
    source = Path(source)
    destination = Path(destination)
    if source.is_symlink() or not source.is_file():
        raise SecureOutputError("ciphertext source must be a regular non-symlink file")
    with source.open("rb") as stream:
        header = stream.read(64)
    if not header.startswith(b"age-encryption.org/v1"):
        raise SecureOutputError("source is not an age ciphertext")
    if destination.is_symlink() or destination.exists():
        raise SecureOutputError("decrypted destination must not already exist or be a symlink")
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
            with path.open("rb") as stream:
                header = stream.read(64)
            if not header.startswith(b"age-encryption.org/v1"):
                raise SecureOutputError(f"ciphertext file has invalid age header: {path.name}")
            encrypted += 1
        elif path.suffix == ".json":
            _validate_sanitized_json(path)
            reports += 1
        else:
            raise SecureOutputError(f"plaintext or unsupported artifact is prohibited: {path.name}")
    return {"encrypted_files": encrypted, "sanitized_reports": reports}

def archive_frames(frame_paths: list[Path], destination: Path) -> dict[str, Any]:
    import tarfile
    import re

    destination = Path(destination)
    if destination.is_symlink() or destination.exists():
        raise SecureOutputError("frame archive destination must not already exist or be a symlink")
    destination.parent.mkdir(parents=True, exist_ok=True)
    seen = set()
    total_bytes = 0
    files = []
    for raw in frame_paths:
        path = Path(raw)
        if path.is_symlink() or not path.is_file() or not re.fullmatch(r"frame_[0-9]{4}\.png", path.name):
            raise SecureOutputError("frame archive accepts only regular numbered PNG files")
        if path.name in seen:
            raise SecureOutputError("duplicate frame in archive input")
        seen.add(path.name)
        total_bytes += path.stat().st_size
        if path.stat().st_size > 64 * 1024 * 1024 or total_bytes > 8 * 1024 * 1024 * 1024:
            raise SecureOutputError("frame archive input exceeds the size limits")
        files.append(path)
    if not files:
        raise SecureOutputError("cannot create an empty frame archive")
    with tarfile.open(destination, mode="w:gz") as archive:
        for path in sorted(files, key=lambda item: item.name):
            info = tarfile.TarInfo(name="frames/" + path.name)
            info.size = path.stat().st_size
            info.mode = 0o600
            info.mtime = 0
            with path.open("rb") as stream:
                archive.addfile(info, stream)
    return {"frame_count": len(files), "archive_size_bytes": destination.stat().st_size, "sha256": _sha256(destination)}


def safe_extract_frame_archive(archive_path: Path, destination: Path, *, allowed_frames: set[int] | None = None, max_frame_bytes: int = 64 * 1024 * 1024, max_total_bytes: int = 8 * 1024 * 1024 * 1024) -> list[dict[str, Any]]:
    import re
    import shutil
    import tarfile
    import tempfile

    archive_path = Path(archive_path)
    destination = Path(destination)
    if archive_path.is_symlink() or not archive_path.is_file():
        raise SecureOutputError("frame archive must be a regular non-symlink file")
    if archive_path.stat().st_size > max_total_bytes:
        raise SecureOutputError("compressed frame archive exceeds the size limit")
    if destination.is_symlink():
        raise SecureOutputError("frame extraction directory must not be a symlink")
    destination.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix="animolume-extract-", dir=destination.parent))
    receipts = []
    seen = set()
    total_bytes = 0
    try:
        with tarfile.open(archive_path, mode="r:gz") as archive:
            members = archive.getmembers()
            if not members or len(members) > 145:
                raise SecureOutputError("frame archive member count is outside the permitted range")
            for member in members:
                if member.isdir() and member.name == "frames":
                    continue
                if not member.isfile() or member.issym() or member.islnk():
                    raise SecureOutputError("frame archive contains a non-regular member")
                if member.name.startswith("/") or "\\" in member.name or ".." in Path(member.name).parts:
                    raise SecureOutputError("frame archive contains a path traversal")
                match = re.fullmatch(r"frames/frame_([0-9]{4})\.png", member.name)
                if not match:
                    raise SecureOutputError("frame archive contains an unexpected path")
                frame = int(match.group(1))
                if allowed_frames is not None and frame not in allowed_frames:
                    raise SecureOutputError("frame archive contains a frame outside its assigned chunk")
                if frame in seen:
                    raise SecureOutputError("frame archive contains a duplicate frame")
                if member.size < 1 or member.size > max_frame_bytes:
                    raise SecureOutputError("frame archive member size is outside the permitted range")
                total_bytes += member.size
                if total_bytes > max_total_bytes:
                    raise SecureOutputError("frame archive exceeds the total extraction size limit")
                seen.add(frame)
                source = archive.extractfile(member)
                if source is None:
                    raise SecureOutputError("frame archive member cannot be read")
                target = staging / f"frame_{frame:04d}.png"
                with source, target.open("xb") as output:
                    shutil.copyfileobj(source, output)
                if target.stat().st_size != member.size:
                    raise SecureOutputError("extracted frame size does not match archive metadata")
                receipts.append({"frame": frame, "size_bytes": member.size, "sha256": _sha256(target)})
        targets = [destination / f"frame_{receipt['frame']:04d}.png" for receipt in receipts]
        if any(target.exists() or target.is_symlink() for target in targets):
            raise SecureOutputError("frame archive would overwrite an existing frame")
        for receipt, target in zip(receipts, targets):
            source = staging / f"frame_{receipt['frame']:04d}.png"
            os.replace(source, target)
        return sorted(receipts, key=lambda item: item["frame"])
    except (tarfile.TarError, OSError, EOFError) as exc:
        raise SecureOutputError("frame archive is corrupt or unreadable") from exc
    finally:
        import shutil
        shutil.rmtree(staging, ignore_errors=True)
