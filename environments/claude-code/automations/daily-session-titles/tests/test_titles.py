import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import session_titles as titles


class SessionTitlesTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        home = Path(temp.name)
        root = home / "projects"
        settings = patch.multiple(titles, HOME=home, ROOT=root)
        settings.start()
        self.addCleanup(settings.stop)
        self.path = root / "project" / "abc.jsonl"
        self.path.parent.mkdir(parents=True)
        rows = [dict(type="user", timestamp="2026-12-17T17:00:00Z",
                     message={"content": "修复登录异常"})]
        rows.extend(dict(type="assistant", message={"content": str(i)}) for i in range(12))
        self.path.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
        self.age(3600)

    def age(self, seconds):
        stamp = time.time() - seconds
        os.utime(self.path, (stamp, stamp))

    def prepare(self, **decision):
        inventory = Path(titles.scan()["inventory"])
        titles.save(inventory.with_name("decisions.json"), [dict(id=0, **decision)])
        return inventory

    def test_preview_apply_and_rescan(self):
        inventory = self.prepare(type="修复", topic="登录异常")
        self.assertEqual(json.loads(inventory.read_text(encoding="utf-8"))[0]["tail_assist"],
                         ["9", "10", "11"])
        before = self.path.read_bytes()
        titles.apply(inventory, False)
        self.assertEqual(before, self.path.read_bytes())
        titles.apply(inventory, True)
        self.assertTrue(inventory.with_name("backup.json").exists())
        self.assertTrue(self.path.read_bytes().startswith(before + b"\n"))
        self.assertEqual(titles.inspect_session(self.path)["old"], "1218｜修复｜登录异常")
        self.age(3600)
        self.assertEqual(titles.scan()["skipped"]["已有规范标题"], 1)

    def test_filters(self):
        with patch.dict(os.environ, CLAUDE_CODE_SESSION_ID="abc"):
            self.assertEqual(titles.scan()["candidates"], 0)
        for seconds in (10, 49 * 3600):
            self.age(seconds)
            self.assertEqual(titles.scan()["candidates"], 0)
        self.age(3600)
        nested = self.path.parent / "abc" / "subagents"
        nested.mkdir(parents=True)
        self.path.rename(nested / self.path.name)
        self.assertEqual(titles.scan()["candidates"], 0)

    def test_unclear_and_invalid(self):
        before = self.path.read_bytes()
        titles.apply(self.prepare(unclear=True), True)
        with self.assertRaises(ValueError):
            titles.apply(self.prepare(type="其他", topic="标题"), True)
        self.assertEqual(before, self.path.read_bytes())

    def test_reject_changed_or_outside(self):
        inventory = self.prepare(type="修复", topic="登录异常")
        self.age(7200)
        with self.assertRaises(ValueError):
            titles.apply(inventory, True)
        with self.assertRaises(ValueError):
            titles.eligible(titles.ROOT / ".." / "abc.jsonl")
