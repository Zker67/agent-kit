"""Exercise the public command in isolated projects."""

from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_docs.py"


class CheckDocsTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "test project"
        self.root.mkdir()
        (self.root / "docs").mkdir()
        self.doc = self.root / "docs" / "index.md"

    def check(self, *args, code=0):
        proc = subprocess.run([sys.executable, "-B", "-X", "utf8", str(SCRIPT),
                               "--root", str(self.root), *args],
                              encoding="utf-8", capture_output=True)
        self.assertEqual(proc.returncode, code, proc.stdout + proc.stderr)
        return proc.stdout + proc.stderr

    def test_relative_images_and_reference_definitions(self):
        (self.root / "图 (1).png").touch()
        self.doc.write_text(
            '![图](../图%20(1).png#example "preview") [folder](../docs/)\n'
            '[ref]: <../图 (1).png> "title"\n'
            '[label](index.md?x=1#here) [ext](https://example.org) [fragment](#title)\n',
            encoding="utf-8-sig")
        self.assertIn("4 local links", self.check("docs/index.md"))

    def test_examples_skipped_and_line_number_preserved(self):
        text = ('~~~md\n[demo](missing)\n~~~\n    [code](missing)\n'
                '`[example](missing)` <!-- [note](missing)\ncontinued -->\n'
                '[broken](missing.md) [outside](../../missing.md)\n')
        self.doc.write_text(text, encoding="utf-8")
        result = self.check("docs/index.md", code=1)
        self.assertIn("index.md:7: missing missing.md", result)
        self.assertIn("1 missing, 1 outside root", result)
        self.assertEqual(text, self.doc.read_text(encoding="utf-8"))

    def test_explicit_glob_counts_only_files(self):
        (self.root / "docs" / "folder.md").mkdir()
        self.doc.write_text('`2 个页面` [unrelated](missing)\n', encoding="utf-8")
        args = ("--count", "docs/index.md", "{n} 个页面", "docs/*.md")
        self.assertIn("stated 2, found 1", self.check(*args, code=1))
        (self.root / "docs" / "other.md").touch()
        self.assertIn("found 2", self.check(*args))
        self.assertIn("1 missing", self.check("docs/index.md", *args, code=1))

    def test_missing_or_ambiguous_claim_is_not_a_mismatch(self):
        self.doc.write_text("2 entries or 3 entries", encoding="utf-8")
        for phrase in ("{n} entries", "{n} scripts", "{n}", "entries"):
            with self.subTest(phrase=phrase):
                self.check("--count", "docs/index.md", phrase, "docs/*.md", code=2)

    def test_invalid_targets(self):
        self.doc.touch()
        self.check("../elsewhere.md", code=2)
        self.check("no-file.md", code=2)
        self.check("--count", "docs/index.md", "{n} entries", "../*.md", code=2)
        self.check(code=2)

    def test_fenced_and_partial_numbers_are_not_claims(self):
        self.doc.write_text(
            '````text\n```\n3 items\n````\n1,002 items\ncount: 2.5\n',
            encoding="utf-8")
        for phrase in ("{n} items", "count: {n}"):
            result = self.check("--count", "docs/index.md", phrase, "docs/*.md", code=2)
            self.assertIn("found 0", result)


if __name__ == "__main__":
    unittest.main()
