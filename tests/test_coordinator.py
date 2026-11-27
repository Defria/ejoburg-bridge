"""Tests for private statement cache helpers."""

from __future__ import annotations

import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

CACHE_PATH = Path(__file__).parents[1] / "custom_components/ejoburg_bridge/cache.py"
SPEC = importlib.util.spec_from_file_location("ejoburg_bridge_cache", CACHE_PATH)
assert SPEC and SPEC.loader
CACHE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CACHE)


class StatementCacheTests(unittest.TestCase):
    def test_atomic_writer_accepts_pdf(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "statement.pdf")
            CACHE.write_pdf_atomically(path, b"%PDF-1.7\nbody")

            self.assertTrue(CACHE.is_valid_pdf(path))
            with open(path, "rb") as handle:
                self.assertEqual(handle.read(), b"%PDF-1.7\nbody")

    def test_atomic_writer_rejects_non_pdf(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "statement.pdf")
            with self.assertRaises(ValueError):
                CACHE.write_pdf_atomically(path, b"<html>login</html>")
            self.assertFalse(os.path.exists(path))

    def test_legacy_public_cache_is_removed(self) -> None:
        with tempfile.TemporaryDirectory() as www:
            root = os.path.join(www, "ejoburg_bridge")
            entry = os.path.join(root, "01KQ55QENZXE3H")
            os.makedirs(entry)
            for name in ("statement_1.pdf", "tariffs_latest.csv", "tariffs_latest.json"):
                Path(entry, name).write_bytes(b"x")

            self.assertEqual(CACHE.remove_legacy_public_cache(root), 3)
            self.assertFalse(os.path.exists(root))

    def test_legacy_cleanup_keeps_unrelated_files(self) -> None:
        with tempfile.TemporaryDirectory() as www:
            root = os.path.join(www, "ejoburg_bridge")
            os.makedirs(root)
            Path(root, "statement.pdf").write_bytes(b"x")
            Path(root, "notes.txt").write_bytes(b"keep")

            self.assertEqual(CACHE.remove_legacy_public_cache(root), 1)
            self.assertTrue(os.path.exists(os.path.join(root, "notes.txt")))

    def test_legacy_cleanup_missing_dir(self) -> None:
        with tempfile.TemporaryDirectory() as www:
            self.assertEqual(
                CACHE.remove_legacy_public_cache(os.path.join(www, "nope")), 0
            )


if __name__ == "__main__":
    unittest.main()
