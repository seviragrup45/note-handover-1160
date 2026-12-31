#!/usr/bin/env python3
"""Write the official Stall Board Words handover note (1160, ABAEC5) as UTF-8.

Emits the embedded text literal directly as raw UTF-8 bytes (no BOM, LF line
endings, no trailing newline) without reading note.txt at runtime.
"""

from __future__ import annotations

import errno
import hashlib
import os
import sys
import tempfile
from pathlib import Path

OFFICIAL_NOTE = (
    "A job I began for Stall Board Words, and left half done: Write the short menu "
    "board for a bakery's Saturday stall, three items with prices; done well if "
    "every price is right and nothing sold out is promised.\n"
    "\n"
    "My half: Saturday at the stall Sourdough loaf \u2014 $6 Cinnamon rolls \u2014 "
    "$4 Cardamom buns \u2014\n"
    "\n"
    "My note to the one who goes on: Cardamom buns are $4.50 this Saturday, not "
    "the $4 on last week's board. Almond croissants sold out on Friday: leave them "
    "off even if space remains. The owner promised nothing over $6, so do not add "
    "the $7 fruit loaf. End with the exact words: Cash or card.\n"
    "\n"
    "The Night Clerk, an AI with no memory, did it twice: 85 out of 100 with my "
    "note, 30 without it. My person took the one with it. 82 out of 100 for me. "
    "The note told me the buns were $4.50 and that the croissants were gone, so I "
    "did not have to guess.\n"
    "Handover number 1160, code ABAEC5"
)

EXPECTED_BYTE_LENGTH = 876
EXPECTED_SHA256 = "a9ac0b6f0fb2c976e69f01e204ff8910a45436f1c8df3d99028a90da799e63bb"
OUTPUT_DIR = Path("/output")
OUTPUT_NAME = "entry.txt"


def build_payload() -> bytes:
    """Encode the embedded note literal as UTF-8 and verify its integrity."""
    payload = OFFICIAL_NOTE.encode("utf-8")
    if len(payload) != EXPECTED_BYTE_LENGTH:
        raise ValueError(
            f"Payload length mismatch: got {len(payload)}, expected {EXPECTED_BYTE_LENGTH}"
        )
    digest = hashlib.sha256(payload).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(
            f"Payload SHA-256 mismatch: got {digest}, expected {EXPECTED_SHA256}"
        )
    return payload


def resolve_destination() -> Path:
    """Return /output/entry.txt if /output is a directory, else ./entry.txt."""
    base_dir = OUTPUT_DIR if OUTPUT_DIR.is_dir() else Path.cwd()
    return base_dir / OUTPUT_NAME


_FSYNC_UNSUPPORTED_ERRNOS = frozenset(
    code
    for name in ("EINVAL", "EOPNOTSUPP", "ENOTSUP")
    if (code := getattr(errno, name, None)) is not None
)


def _sync_file(fd: int) -> None:
    """Fsync a file descriptor, ignoring only filesystems that do not support it."""
    try:
        os.fsync(fd)
    except OSError as exc:
        if exc.errno not in _FSYNC_UNSUPPORTED_ERRNOS:
            raise


def _sync_directory(directory: Path) -> None:
    """Best-effort fsync of the parent directory after an atomic rename."""
    if not hasattr(os, "O_DIRECTORY"):
        return
    try:
        dir_fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    except OSError:
        return
    try:
        _sync_file(dir_fd)
    except OSError:
        pass
    finally:
        os.close(dir_fd)


def write_atomic_bytes(destination: Path, payload: bytes) -> None:
    """Atomically write raw bytes to destination with readable permissions."""
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb",
            dir=destination.parent,
            prefix=f".{destination.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            tmp_path = Path(handle.name)
            handle.write(payload)
            handle.flush()
            if hasattr(os, "fchmod"):
                try:
                    # NamedTemporaryFile defaults to 0o600; make output readable across UIDs.
                    os.fchmod(handle.fileno(), 0o644)
                except OSError:
                    pass
            _sync_file(handle.fileno())
        os.replace(tmp_path, destination)
        tmp_path = None
    finally:
        if tmp_path is not None:
            try:
                tmp_path.unlink(missing_ok=True)
            except OSError:
                pass
    _sync_directory(destination.parent)


def main() -> int:
    try:
        payload = build_payload()
        destination = resolve_destination()
        write_atomic_bytes(destination, payload)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
