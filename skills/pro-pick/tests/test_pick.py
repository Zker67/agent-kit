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
            if action == "build":
                args.append("--feedback")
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

    def review_fixture(self):
        for name in ("sample.mp4", "still.jpg", "sound.wav"):
            (self.root / name).touch()
        slot = self.manifest["slots"][0]
        self.manifest.update(preset="review", fps=24, slots=[slot])
        slot.update(candidates=[dict(candidate("a"), type="video", src="sample.mp4")],
                    options=["看得清", "太快了"], clip=[12, 48], audio="sound.wav",
                    frames=[{"label": "对照", "src": "still.jpg", "frame": 50,
                             "boxes": [[0, 5, 30, 95, "文字"]]}])
        return slot

    def test_review_counts_and_legacy_presets(self):
        slot = self.review_fixture()
        for preset in ("review", "media", "approve"):
            self.manifest["preset"] = preset
            for item, status in (({"answer": "看得清", "chosen": None}, "选择"),
                                 ({"answer": "太快了", "more": True, "verdict": "重做"}, "再找"),
                                 ({"verdict": "保留", "chosen": "a"}, "选择"),
                                 ({"verdict": "微调"}, "再找"), ({"verdict": "再看"}, "仅反馈"),
                                 ({"priority": True}, "仅反馈"), ({"note": "再慢一点"}, "仅反馈"),
                                 ({"reviewed": True, "answer": None}, "跳过"),
                                 ({"previousFeedback": {"id": "S1", "answer": "旧选项"}}, "跳过")):
                with self.subTest(preset=preset, item=item):
                    report = self.invoke(feedback={"decisions": [{"id": "S1", **item}]})
                    self.assertIn(status + " 1", report)
        del self.manifest["preset"], slot["options"]
        self.assertIn("仅反馈 1", self.invoke(feedback={"decisions": [{"id": "S1", "priority": True}]}))

    def test_review_manifest_validation(self):
        slot = self.review_fixture()
        for fields in ({"fps": 0}, {"fps": True}, {"blind": 1}, {"spoiler": "true"},
                       {"action": "flag"}, {"main": ["missing"]}, {"previous": {"round": 1}}):
            with self.subTest(fields=fields), patch.dict(self.manifest, fields):
                self.invoke(ok=False)
        for fields in ({"options": ["a", "a"]}, {"options": [" "]}, {"clip": [0, 0]},
                       {"clip": [-1, 10]}, {"clip": [0, True]}, {"mode": "multi"},
                       {"audio": "../sound.wav"}, {"frames": {}}, {"compare": 1}):
            with self.subTest(fields=fields), patch.dict(slot, fields):
                self.invoke(ok=False)
        for fields in ({"frame": -1}, {"src": "https://example.invalid/image"},
                       {"boxes": [[80, 0, 25, 10, "越界"]]}, {"boxes": [[0, 0, 0, 5, "空"]]},
                       {"boxes": [[0, 0, 10, 10]]}, {"boxes": [[True, 0, 10, 10, "位置"]]}):
            with self.subTest(fields=fields), patch.dict(slot["frames"][0], fields):
                self.invoke(ok=False)
        slot["candidates"][0].update(type="image", src="still.jpg")
        self.invoke(ok=False)
        del slot["clip"], self.manifest["fps"]
        slot["frames"][0]["frame"] = None
        pin = {"src": "still.jpg", "frame": None, "x": 0, "y": 1}
        self.assertIn("仅反馈 1", self.invoke(feedback={"decisions": [{"id": "S1", "pins": [pin]}]}))
        (self.root / "other.jpg").touch()
        slot["frames"][0]["src"] = "other.jpg"
        self.assertIn("仅反馈 1", self.invoke(feedback={"decisions": [{"id": "S1", "pins": [pin]}]}))
        slot["frames"] *= 2
        self.invoke(ok=False)

    def test_review_decisions_and_pin_bounds(self):
        self.review_fixture()
        pin = {"src": "sample.mp4", "frame": 12, "x": .25, "y": 1, "note": "左下角"}
        still = dict(pin, src="still.jpg", frame=50)
        row = {"id": "S1", "pins": [pin, dict(pin, frame=47), still]}
        self.assertIn("仅反馈 1", self.invoke(feedback={"decisions": [row]}))
        for item in ({"answer": "未提供"}, {"priority": 1}, {"verdict": "未知"},
                     {"verdict": "保留", "candidateNotes": [{"id": "a", "issue": True}]},
                     {"previousFeedback": {"id": "S1", "pins": [None]}},
                     {"verdict": "保留", "more": True}, {"verdict": "微调", "chosen": "a"},
                     {"issue": True, "verdict": "保留"}, {"previousFeedback": {"id": "other"}},
                     {"pins": [pin] * 51}, {"pins": [dict(pin, frame=48)]},
                     {"pins": [dict(pin, frame=11)]}, {"pins": [dict(pin, x=True)]},
                     {"pins": [dict(pin, y=1.2)]}, {"pins": [dict(pin, src="missing.jpg")]},
                     {"pins": [dict(still, frame=None)]}):
            with self.subTest(item=item):
                self.invoke(feedback={"decisions": [{"id": "S1", **item}]}, ok=False)

    def test_build_feedback_is_validated_and_keeps_prior_round_separate(self):
        self.review_fixture()
        previous = {"id": "S1", "note": "字太小", "interpretation": "放大文字"}
        self.manifest.update(round=2, main=["S1"], previous={"round": 1, "decisions": [previous]})
        row = {"id": "S1", "answer": "看得清", "previousFeedback": previous, "note": "</script>"}
        feedback = {"round": 2, "decisions": [row]}
        self.invoke("build", feedback=feedback)
        page = self.output.read_text(encoding="utf-8")
        embedded = json.loads(page.split('<script id="manifest" type="application/json">')[1].split("</script>")[0])
        self.assertEqual(embedded["focus"], self.manifest["main"])
        self.assertEqual(embedded["initialFeedback"]["decisions"], [row])
        self.assertTrue(embedded["feedbackRevision"])
        self.assertEqual(json.loads(self.file.read_text(encoding="utf-8-sig")), self.manifest)
        for changes in ({"id": "other"}, {"round": 1}, {"decisions": [dict(row, answer="陌生回答")]}):
            stale = {**feedback, **changes}
            self.invoke("build", feedback=stale, ok=False)
            self.assertEqual(self.output.read_text(encoding="utf-8"), page)
            with patch.dict(self.manifest, initialFeedback={"id": "example", **stale}):
                self.invoke(ok=False)


if __name__ == "__main__":
    unittest.main()
