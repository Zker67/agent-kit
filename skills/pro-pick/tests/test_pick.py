"""Offline coverage for the pro-pick command-line interface."""

import contextlib
import io
import json
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/pick.py"
main = runpy.run_path(str(SCRIPT))["main"]


def candidate(cid):
    return {"id": cid, "type": "text", "label": cid, "content": "示例",
            "license": "unknown", "source": "fixture"}


class PickTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.file = self.root / "manifest.json"
        self.result = self.root / "result.json"
        self.output = self.root / "index.html"
        self.manifest = {
            "id": "example", "round": 1, "topic": "确认风格",
            "slots": [
                {"id": "S1", "name": "标题", "scene": "首页", "group": "导航",
                 "candidates": [candidate("a"), candidate("b")]},
                {"id": "S2", "name": "子标题", "scene": "首页", "group": "导航",
                 "preset": "batch", "min": 2, "max": 2,
                 "candidates": [candidate("a"), candidate("b"), candidate("c")]},
            ],
        }

    def invoke(self, action="check", feedback=None, force=False, ok=True):
        self.file.write_text(json.dumps(self.manifest), encoding="utf-8-sig")
        args = [str(SCRIPT), action, str(self.file)]
        if feedback is not None:
            result = {"id": "example", "round": 1, "decisions": [], **feedback}
            self.result.write_text(json.dumps(result), encoding="utf-8")
            args.append(str(self.result))
        if force:
            args.append("--force")
        output = io.StringIO()
        with patch.object(sys, "argv", args), contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            self.assertEqual(main(), 0 if ok else 1, output.getvalue())
        return output.getvalue()

    def test_build_escapes_embedded_html_and_protects_custom_page(self):
        text = "<!-- </ScRiPt><div>示例</div> -->"
        self.manifest["slots"][0]["candidates"][0].update(type="code", content=text)
        self.invoke("build")
        content = self.output.read_text(encoding="utf-8")
        embedded = content.split('<script id="manifest" type="application/json">')[1].split("</script>")[0]
        self.assertNotIn("<", embedded)
        self.assertEqual(json.loads(embedded), self.manifest)
        self.manifest["topic"] = "调整风格"
        self.invoke("build")
        self.assertIn("调整风格", self.output.read_text(encoding="utf-8"))
        self.output.write_text("custom", encoding="utf-8")
        self.invoke("build", ok=False)
        self.assertEqual(self.output.read_text(encoding="utf-8"), "custom")
        self.invoke("build", force=True)
        self.assertNotEqual(self.output.read_text(encoding="utf-8"), "custom")
        self.manifest["slots"] = []
        before = self.output.read_bytes()
        self.invoke("build", force=True, ok=False)
        self.assertEqual(self.output.read_bytes(), before)

    def test_flag_feedback_is_not_a_positive_selection(self):
        self.manifest["action"] = "flag"
        feedback = {"decisions": [{"id": "S1", "chosen": "a"},
                                  {"id": "S2", "candidateNotes": [{"id": "c", "issue": True}]}]}
        self.assertIn("问题 2", self.invoke(feedback=feedback))
        self.manifest["action"] = "unknown"
        self.invoke(ok=False)

    def test_media_paths(self):
        item = self.manifest["slots"][0]["candidates"][0]
        item.update(type="html", src="demo%20view.html")
        self.invoke(ok=False)
        (self.root / "demo view.html").write_text("<p>demo</p>", encoding="utf-8")
        self.invoke()
        for src in ("https://example.invalid/test", "/a.png", "file:///a", "//host/a",
                    "..%2Foutside", "..\\outside", "data:text/plain,a"):
            with self.subTest(src=src):
                item["src"] = src
                self.invoke(ok=False)
        self.file = self.root / "round-2/manifest.json"
        self.file.parent.mkdir()
        self.manifest["round"] = 2
        item["src"] = "../demo%20view.html"
        self.invoke()
        item["src"] = "../../outside"
        self.assertIn("超出", self.invoke(ok=False))

    def test_manifest_schema_and_distinct_ids(self):
        for fields in ({"round": True}, {"round": -1}, {"focus": ["S3"]},
                       {"review": "unknown"}, {"preset": "other"}):
            with self.subTest(fields=fields), patch.dict(self.manifest, fields):
                self.invoke(ok=False)
        slot = self.manifest["slots"][0]
        for fields in ({"id": "S2"}, {"candidates": [candidate("a")] * 2},
                       {"featured": 1}, {"mode": "multi", "min": 2, "max": 1}):
            with self.subTest(fields=fields), patch.dict(slot, fields):
                self.invoke(ok=False)
        for fields in ({"type": "palette", "colors": []}, {"type": "other"}, {"content": None}):
            with self.subTest(fields=fields), patch.dict(slot["candidates"][0], fields):
                self.invoke(ok=False)

    def test_sparse_feedback_and_counts(self):
        self.manifest.update(review="sample", focus=["S1"], understanding="偏好短文案")
        self.manifest["slots"][0].update(question="标题要再短些吗？", change="去掉副标题", featured=True)
        report = self.invoke(feedback={
            "overall": "简洁", "groupNotes": [{"group": "导航", "note": "保留入口"}],
            "decisions": [{"id": "S1", "note": "少一行"}],
        })
        for phrase in ("仅反馈 1", "跳过 1", "整体意见 有", "组意见 1"):
            self.assertIn(phrase, report)
        self.assertFalse(self.output.exists())
        self.assertIn("跳过 2", self.invoke(feedback={"overall": "暂不改"}))
        self.assertIn("低于 min 1", self.invoke(feedback={"decisions": [{"id": "S2", "chosen": ["a"]}]}))
        self.assertIn("选择 2", self.invoke(feedback={"decisions": [
            {"id": "S1", "chosen": "b", "more": False, "note": ""},
            {"id": "S2", "chosen": ["a", "b"], "candidateNotes": [{"id": "c", "issue": True}]},
        ]}))
        self.assertIn("问题 2", self.invoke(feedback={"decisions": [
            {"id": "S1", "issue": True, "chosen": "a"},
            {"id": "S2", "candidateNotes": [{"id": "c", "issue": True}]},
        ]}))

    def test_legacy_candidate_focus_only_without_review(self):
        self.manifest["focus"] = ["a", "b"]
        self.assertIn("已忽略", self.invoke("build"))
        self.assertIn("focus", json.loads(self.file.read_text(encoding="utf-8-sig")))
        self.manifest["review"] = "sample"
        self.invoke(ok=False)

    def test_conflicting_and_stale_feedback(self):
        for feedback in ({"id": "other"}, {"round": 2}, {"round": True},
                         {"decisions": [{"id": "S1"}] * 2},
                         {"groupNotes": [{"group": "missing", "note": "x"}]}):
            with self.subTest(feedback=feedback):
                self.invoke(feedback=feedback, ok=False)
        for item in ({"id": "unknown"}, {"chosen": "c"}, {"chosen": ["a"]}, {"issue": 1},
                     {"chosen": "a", "more": True}, {"issue": True, "more": True},
                     {"candidateNotes": [{"id": "missing", "note": "x"}]},
                     {"candidateNotes": [{"id": "a", "issue": True}], "chosen": "a"},
                     {"id": "S2", "chosen": "b"}, {"id": "S2", "chosen": ["b", "b"]},
                     {"id": "S2", "chosen": ["a", "b", "c"]}):
            with self.subTest(item=item):
                self.invoke(feedback={"decisions": [{"id": "S1", **item}]}, ok=False)


if __name__ == "__main__":
    unittest.main()
