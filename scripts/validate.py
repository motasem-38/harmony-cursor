"""Run all portable format tests plus native libXcursor checks when available."""
import json
import platform
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    if sys.flags.optimize:
        raise RuntimeError("Optimized Python disables parser assertions; run validation without -O")
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), pattern="test_*.py")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    import PIL
    from snapshot import fingerprint
    report = {"tests": result.testsRun, "failures": len(result.failures), "errors": len(result.errors),
              "skipped": [(test.id(), reason) for test, reason in result.skipped],
              "success": result.wasSuccessful(), "python": platform.python_version(), "pillow": PIL.__version__,
              "platform": platform.platform(), "artifact_sha256": fingerprint(), "target_os_testing": {"Windows": "NOT TESTED", "macOS": "NOT TESTED",
              "Linux": "Native libXcursor decoder test where library available; separate desktop smoke-test report"}}
    folder = ROOT / "build"
    folder.mkdir(exist_ok=True)
    (folder / "validation.json").write_text(json.dumps(report, indent=2) + "\n")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
