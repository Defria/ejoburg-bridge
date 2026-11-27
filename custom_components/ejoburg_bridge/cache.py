"""Helpers for safely caching downloaded documents."""

from __future__ import annotations

import os
import tempfile


def is_valid_pdf(path: str) -> bool:
    """Return whether a cached file starts with the PDF signature."""
    try:
        with open(path, "rb") as handle:
            return handle.read(5) == b"%PDF-"
    except OSError:
        return False


def write_pdf_atomically(path: str, contents: bytes) -> None:
    """Validate and atomically replace a cached PDF."""
    if not contents.startswith(b"%PDF-"):
        raise ValueError("Statement response was not a valid PDF")
    directory = os.path.dirname(path)
    os.makedirs(directory, mode=0o700, exist_ok=True)
    descriptor, temporary_path = tempfile.mkstemp(prefix=".statement-", dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(contents)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary_path, path)
    finally:
        if os.path.exists(temporary_path):
            os.unlink(temporary_path)


_LEGACY_SUFFIXES = (".pdf", ".csv", ".json")


def remove_legacy_public_cache(legacy_root: str) -> int:
    """Delete files older releases wrote under the public ``www`` folder.

    Versions before 0.3 cached statements in ``www/ejoburg_bridge/``, which
    Home Assistant serves unauthenticated at ``/local/``. Only files this
    integration created (PDF/CSV/JSON and atomic-write temp files) are removed;
    anything else is left in place. Empty directories are then pruned.
    Returns the number of files removed.
    """
    if not os.path.isdir(legacy_root) or os.path.islink(legacy_root):
        return 0
    removed = 0
    for directory, subdirs, files in os.walk(legacy_root, topdown=False):
        for name in files:
            path = os.path.join(directory, name)
            if os.path.islink(path):
                continue
            if name.lower().endswith(_LEGACY_SUFFIXES) or name.startswith(
                ".statement-"
            ):
                try:
                    os.unlink(path)
                    removed += 1
                except OSError:
                    pass
        try:
            os.rmdir(directory)
        except OSError:
            pass
    return removed
