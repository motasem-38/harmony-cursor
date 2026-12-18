import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from common import ROOT


class ReleaseSafetyTests(unittest.TestCase):
    def test_fingerprints_include_verification_code(self):
        from snapshot import fingerprint
        values = fingerprint()
        for relative in ("scripts/validate.py", "scripts/snapshot.py", "scripts/package.py", "tests/test_release.py", "tests/common.py"):
            self.assertIn(relative, values)
        self.assertFalse(any("__pycache__" in relative for relative in values))

    def test_failed_validation_is_rejected_even_optimized(self):
        with tempfile.TemporaryDirectory(prefix="harmony-test-", dir="/tmp/opencode") as temporary:
            folder = Path(temporary)
            (folder / "build").mkdir()
            (folder / "build/validation.json").write_text(json.dumps({"success": False}))
            code = f"import sys\nfrom pathlib import Path\nsys.path.insert(0, {str(ROOT / 'scripts')!r})\nimport package\npackage.ROOT = Path({temporary!r})\npackage.package()"
            for flags in ([], ["-O"]):
                result = subprocess.run([sys.executable, *flags, "-c", code], capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Refusing to package failed tests", result.stderr)

    def test_unsafe_zip_member_is_rejected_even_optimized(self):
        with tempfile.TemporaryDirectory(prefix="harmony-test-", dir="/tmp/opencode") as temporary:
            output = str(Path(temporary) / "bad.zip")
            code = f"import sys\nfrom pathlib import Path\nsys.path.insert(0, {str(ROOT / 'scripts')!r})\nfrom package import write_zip\nwrite_zip(Path({output!r}), [(Path({str(ROOT / 'LICENSE')!r}), '../escape')])"
            result = subprocess.run([sys.executable, "-O", "-c", code], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Unsafe ZIP member", result.stderr)

    def test_changed_asset_snapshot_is_rejected(self):
        from snapshot import verify
        with tempfile.TemporaryDirectory(prefix="harmony-test-", dir="/tmp/opencode") as temporary:
            folder = Path(temporary)
            file = folder / "asset"
            file.write_bytes(b"tested")
            values = {"asset": hashlib.sha256(file.read_bytes()).hexdigest()}
            with patch("snapshot.ROOT", folder), patch("snapshot.fingerprint", return_value=values):
                verify(values)
                file.write_bytes(b"changed")
                with self.assertRaisesRegex(ValueError, "Asset changed"):
                    verify(values)

    def test_optimized_validation_is_rejected(self):
        result = subprocess.run([sys.executable, "-O", str(ROOT / "scripts/validate.py")], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Optimized Python disables parser assertions", result.stderr)
