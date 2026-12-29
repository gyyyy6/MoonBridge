"""Exercise the Node entry point, including real exit codes and failed writes."""

import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "_build/js/debug/build/cli/cli.js"


class CliTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run(["moon", "build", "--target", "js"], cwd=ROOT, check=True)

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.source = self.work / "demo lib.mbti"
        self.source.write_text('package "demo/lib"\n\npub fn id(Int) -> Int\n', encoding="utf-8")

    def expect(self, code, message, *args):
        result = subprocess.run(
            ["node", CLI, *args], cwd=self.work, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, encoding="utf-8",
        )
        self.assertEqual(result.returncode, code, result.stdout)
        self.assertIn(message, result.stdout)

    def test_manifest(self):
        self.expect(2, "unreadable or empty manifest", "--list", "list.txt")
        manifest = self.work / "list.txt"
        manifest.write_bytes(b" \r\n")
        self.expect(2, "unreadable or empty manifest", "--list", manifest)
        manifest.write_bytes(b"demo lib.mbti\r\n")
        self.expect(0, "passed=1 failed=0", "--graph", "--list", manifest)

    def test_arguments(self):
        self.expect(2, "usage:", "--quiet")
        self.expect(2, "missing value", "--list")
        self.expect(2, "unknown option", "--bogus")
        self.expect(2, "require --gen", "--bind", "demo/lib", self.source)
        self.expect(2, "needs --guest", "--gen", "out", "--guest-out", "guest", self.source)

    def test_missing_inputs(self):
        self.expect(1, "cannot read file", "missing.mbti")
        for flag in ("--bind", "--guest"):
            self.expect(1, f"FAIL {flag} demo/missing", "--gen", "out", flag, "demo/missing", self.source)
        self.assertFalse((self.work / "out").exists())

    def test_generated_files(self):
        self.expect(0, "symbols=1", "--gen", "generated files", "--guest", "demo/lib",
                    "--bind", "demo/lib", "--guest-out", "guest files", self.source)
        module = self.work / "generated files/moonbridge/demo__lib"
        for ext in (".py", ".pyi"):
            self.assertIn("def id(", module.with_suffix(ext).read_text(encoding="utf-8"))
        guest = self.work / "guest files/guest.mbt"
        self.assertIn("demo/lib::id", guest.read_text(encoding="utf-8"))

    def test_failed_write(self):
        (self.work / "out/moonbridge/py.typed").mkdir(parents=True)
        self.expect(1, "cannot write py.typed", "--gen", "out", self.source)


if __name__ == "__main__":
    unittest.main()
