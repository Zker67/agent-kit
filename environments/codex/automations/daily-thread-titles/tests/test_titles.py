import io
import json
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from scripts import daily_thread_titles as titles


class TitleTests(unittest.TestCase):
    def test_scan_and_apply(self):
        now = int(time.time())
        base = dict(name=None, createdAt=1704038400, updatedAt=now)  # Jan 1 in Shanghai
        rows = {
            "recent": dict(base, id="recent", archived=True),
            "old": dict(base, id="old", updatedAt=now - 49 * 3600),
            "child": dict(base, id="child", parentThreadId="recent"),
            "standard": dict(base, id="standard", name="0101｜设计｜页面布局"),
            "current": dict(base, id="current"),
        }
        rpc = Mock()
        rpc.read.side_effect = lambda key, **kwargs: rows[key].copy()

        def call(method, params):
            if method == "thread/list":
                keys = ["recent"] if params["archived"] else ["child", "standard", "old"]
                return {"data": [rows[k] for k in keys]}
            if method == "thread/turns/list":
                return {"data": []}
            self.assertEqual(method, "thread/name/set")
            rows[params["threadId"]]["name"] = params["name"]

        rpc.call.side_effect = call
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(titles, "HOME", Path(directory)),
            patch.object(titles, "protocol", return_value=[]),
            patch.object(titles, "find_codex"),
            patch.object(titles, "RPC", return_value=rpc) as server,
            redirect_stdout(io.StringIO()) as output,
        ):
            args = SimpleNamespace(work_dir=directory, current_thread_id="current", codex=None)
            self.assertEqual(titles.scan(args), 0)
            result = json.loads(output.getvalue())
            self.assertEqual(result["standardCount"], 1)
            candidates = titles.load(result["candidates"])
            self.assertEqual({c["id"] for c in candidates}, {"recent", "current"})
            self.assertEqual([c["id"] for c in candidates if c["current"]], ["current"])
            args.inventory = Path(result["inventory"])
            args.decisions = args.inventory.with_name("decisions.json")
            titles.dump(args.decisions, [{"id": "recent", "type": "功能", "topic": "添加搜索"}])
            args.dry_run = True
            self.assertEqual(titles.apply(args), 0)
            server.assert_called_once()
            self.assertIsNone(rows["recent"]["name"])
            args.dry_run = False
            self.assertEqual(titles.apply(args), 0)
            self.assertEqual(rows["recent"]["name"], "0101｜功能｜添加搜索")
            self.assertTrue(rows["recent"]["archived"])
            self.assertIn("已修改 1，已规范跳过 1，主题不明保留 1，失败 0。", output.getvalue())
            self.assertNotIn("两个月", output.getvalue())
            self.assertEqual(titles.apply(args), 0)
            self.assertTrue(output.getvalue().endswith("今日无需修改\n"))
            self.assertEqual(sum(c.args[0] == "thread/name/set" for c in rpc.call.call_args_list), 1)

    def test_changed_thread(self):
        rpc = Mock()
        rpc.read.return_value = {"name": None, "updatedAt": 2}
        row = dict(id="changed", name=None, updatedAt=1, state={})
        with self.assertRaisesRegex(RuntimeError, "已活动"):
            titles.rename_one(rpc, row, "0101｜设计｜页面布局")
        rpc.call.assert_not_called()

    def test_reject_invalid_input(self):
        self.assertFalse(titles.is_standard("0101｜功能｜添加｜搜索"))
        with self.assertRaises(ValueError):
            titles.prepare({"complete": False}, [])
        inventory = {"complete": True, "records": [{"id": "a", "standard": False}]}
        for decisions in [[{"id": "b"}], [{"id": "a", "unclear": True}] * 2]:
            with self.assertRaises(ValueError):
                titles.prepare(inventory, decisions)
