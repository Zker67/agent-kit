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

    def embedded(self):
        page = self.output.read_text(encoding="utf-8")
        return json.loads(page.split('<script id="manifest" type="application/json">')[1].split("</script>")[0])

    def test_advice_notice_includes_unsampled_slots_without_answering(self):
        first, batch = self.manifest["slots"]
        self.manifest["focus"] = ["S1"]
        first["suggestion"] = "选 B。标题更短。"
        batch["action"] = "flag"
        self.assertIn("1 道非盲选题缺少 AI 建议（S2）", self.invoke("build"))
        self.assertEqual(self.embedded(), self.manifest)
        batch["blind"] = True
        self.assertNotIn("缺少 AI 建议", self.invoke("build"))

    def test_advice_notice_for_review_questions_only(self):
        slot = self.review_fixture()
        self.assertIn("缺少 AI 建议（S1）", self.invoke("build"))
        self.manifest["blind"] = True
        self.assertNotIn("缺少 AI 建议", self.invoke("build"))
        slot.update(blind=False, options=[])
        self.assertNotIn("缺少 AI 建议", self.invoke("build"))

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
        self.invoke("build")
        self.assertEqual(self.embedded()["candidateFocus"], ["a", "b"])
        self.assertNotIn("focus", self.embedded())
        self.assertIn("focus", json.loads(self.file.read_text(encoding="utf-8-sig")))
        self.manifest["review"] = "sample"
        self.invoke(ok=False)

    def test_negative_batch_intent_and_views_survive_build(self):
        slot = self.manifest["slots"][1]
        self.manifest.update(preset="batch", slots=[slot], focus=["a"], flagged=["b"],
                             similar=["a"], refined=["b"], tired=["c"])
        decision = {"id": "S2", "chosen": ["a"], "views": {"a": "小图"}}
        for intent in ("选出需要修正的图标", "标记上一轮修正后仍需调整的图标"):
            self.manifest["intent"] = intent
            feedback = {"intent": intent, "decisions": [decision]}
            self.assertIn("问题 1", self.invoke("build", feedback=feedback))
            built = self.embedded()
            self.assertEqual(built["slots"][0]["action"], "flag")
            self.assertEqual(built["initialFeedback"]["decisions"], [decision])
            self.assertEqual(built["initialFeedback"]["intent"], intent)
            for key in ("flagged", "similar", "refined", "tired"):
                self.assertEqual(built[key], self.manifest[key])
        for overrides in ({"action": "pick"}, {"intent": "选出不需要修正的图标"}):
            with patch.dict(self.manifest, overrides):
                self.assertIn("低于 min 1", self.invoke(feedback={"decisions": [decision]}))
        for views in ({"stale": "小图"}, {"a": ""}, []):
            self.invoke(feedback={"decisions": [dict(decision, views=views)]}, ok=False)
        self.manifest["candidateFocus"] = ["z"]
        self.invoke(ok=False)

    def test_legacy_negative_intent_only_applies_to_effective_batch_slots(self):
        self.manifest["intent"] = "选出需要修正的图标"
        copy, batch = self.manifest["slots"]
        copy["preset"] = "editorial"
        feedback = {"decisions": [{"id": "S1", "chosen": "a"}, {"id": "S2", "chosen": ["a", "b"]}]}
        for defaults in ({}, {"preset": "batch"}):
            with patch.dict(self.manifest, defaults):
                self.assertIn("选择 1，问题 1", self.invoke("build", feedback=feedback))
                built = self.embedded()
                self.assertEqual(built["slots"][0].get("action", built.get("action", "pick")), "pick")
                self.assertEqual(built["slots"][1]["action"], "flag")
        del batch["preset"]
        self.manifest["preset"] = "batch"
        self.assertIn("选择 1，问题 1", self.invoke(feedback=feedback))
        batch["action"] = "pick"
        self.assertIn("选择 2，问题 0", self.invoke(feedback=feedback))

    def test_withdrawn_choices_remain_skipped(self):
        rows = [{"id": "S1", "reviewed": False, "changed": True, "chosen": None},
                {"id": "S2", "reviewed": False, "changed": True, "chosen": []}]
        self.assertIn("跳过 2", self.invoke("build", feedback={"decisions": rows}))
        self.assertEqual(self.embedded()["initialFeedback"]["decisions"], rows)
        for field in ("reviewed", "changed"):
            self.invoke(feedback={"decisions": [{**rows[0], field: 1}]}, ok=False)

    def test_variant_paths_and_labels(self):
        item = self.manifest["slots"][0]["candidates"][0]
        (self.root / "preview.png").touch()
        self.manifest["viewLabels"] = {"src": "当前", "baseSrc": "小图"}
        for kind in ("html", "image"):
            item.update(type=kind, src="preview.png", baseSrc="preview.png#xywh=0,0,8,8",
                        variants={"详情": "preview.png"})
            item["trialSrc"] = "preview.png"
            self.invoke("build")
            self.assertEqual(self.embedded()["slots"][0]["candidates"][0]["variants"]["试样"], "preview.png")
            for key in ("baseSrc", "baseBefore", "before", "trialSrc", "variants"):
                with patch.dict(item, {key: {"详情": "../missing"} if key == "variants" else "../missing"}):
                    self.invoke(ok=False)
        self.manifest["viewLabels"]["src"] = None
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

    def test_answer_actions_are_opt_in_except_for_exact_legacy_pair(self):
        slot = self.review_fixture()
        slot["options"] = ["保留新版", "还想改"]
        row = {"id": "S1", "answer": "还想改"}
        feedback = {"decisions": [row]}
        self.assertIn("再找 1", self.invoke("build", feedback=feedback))
        self.assertEqual(self.embedded()["slots"][0]["answerActions"], {"保留新版": "keep", "还想改": "redo"})
        for changes in ({"chosen": "a"}, {"verdict": "保留"}, {"answer": "保留新版", "more": True}):
            self.invoke(feedback={"decisions": [dict(row, **changes)]}, ok=False)
        with patch.dict(slot, answerActions={}):
            self.assertIn("选择 1", self.invoke(feedback=feedback))
        slot["options"].append("不确定")
        self.assertIn("选择 1", self.invoke(feedback=feedback))
        slot["answerActions"] = {"还想改": "redo"}
        self.assertIn("再找 1", self.invoke(feedback=feedback))
        for mapping in ({"未知": "keep"}, {"还想改": "unknown"}, []):
            with patch.dict(slot, answerActions=mapping):
                self.invoke(ok=False)

    def test_reference_feedback_counts_as_one_question_and_uses_its_own_source_frames(self):
        slot = self.review_fixture()
        (self.root / "old.mp4").touch()
        ref = dict(slot, id="ref", referenceFor="S1", options=[],
                   candidates=[dict(candidate("old"), type="video", src="old.mp4", frames=[300, 336])])
        self.manifest["slots"].append(ref)
        pin = {"candidate": "old", "side": "old", "order": 0, "src": "old.mp4",
               "frame": 13, "sourceFrame": 301, "x": 0, "y": 1}
        row = {"id": "ref", "referenceFor": "S1", "pins": [pin], "sourceFrames": [300, 336]}
        report = self.invoke(feedback={"decisions": [row]})
        self.assertIn("仅反馈 1", report)
        self.assertIn("跳过 0", report)
        for annotation in ({"candidateNotes": [{"id": "old", "note": "左侧"}]},
                           {"priority": True}, {"note": "较暗"}):
            report = self.invoke(feedback={"decisions": [{"id": "ref", **annotation}, {"id": "S1"}]})
            self.assertIn("仅反馈 1", report)
            self.assertIn("跳过 0", report)
        for pair in ([row, {"id": "S1", "chosen": "a"}], [{"id": "S1", "chosen": "a"}, row]):
            report = self.invoke(feedback={"decisions": pair})
            self.assertIn("选择 1", report)
            self.assertIn("仅反馈 0", report)
        for bad in ({"side": "a"}, {"candidate": "a"}, {"src": "sample.mp4"}, {"sourceFrame": 302},
                    {"order": -1}):
            self.invoke(feedback={"decisions": [dict(row, pins=[{**pin, **bad}])]}, ok=False)
        for bad in ({"chosen": "old"}, {"referenceFor": "ref"}, {"sourceFrames": [0, 36]}):
            self.invoke(feedback={"decisions": [{**row, **bad}]}, ok=False)
        for bad in ({"referenceFor": "ref"}, {"group": "别组"}, {"fps": 30}, {"clip": [0, 35]}):
            with patch.dict(ref, bad):
                self.invoke(ok=False)
        with patch.dict(self.manifest, focus=["ref"]):
            self.invoke(ok=False)
        ref["candidates"][0]["src"] = "./sample.mp4#t=0"
        self.invoke(ok=False)

    def test_waveforms_follow_local_tracks_and_clip_bounds(self):
        slot = self.review_fixture()
        slot["tracks"] = [{"label": "对白", "src": "sound.wav"}]
        # A short track must keep its leading samples at the original times.
        with patch("shutil.which", return_value="ffmpeg"), patch("subprocess.run") as decode:
            decode.return_value.stdout = bytes([128, 149, 86] + [128]*10)
            self.invoke("build")
            peaks = self.embedded()["waveforms"]["S1"]
            self.assertEqual(len(peaks), 2)
            self.assertEqual(peaks[0][:3], [42, 0, 0])
            self.assertEqual(peaks[1], peaks[0])
            for call, name in zip(decode.call_args_list, ("sample.mp4", "sound.wav"), strict=True):
                args = call.args[0]
                self.assertEqual(Path(args[args.index("-i")+1]), self.root.resolve() / name)
                self.assertEqual(float(args[args.index("-ss")+1]), .5)
                self.assertEqual(float(args[args.index("-t")+1]), 1.5)
            decode.reset_mock()
            self.invoke("check")
            self.assertFalse(decode.called)
            slot["blind"] = True
            self.invoke("build")
            self.assertFalse(decode.called)

    def test_timeline_without_decoder_or_audio_keeps_events(self):
        slot = self.review_fixture()
        slot["moments"] = [{"at": 18, "title": "落地"}]
        for exe in (None, "ffmpeg"):
            with patch("shutil.which", return_value=exe), patch("subprocess.run", side_effect=OSError):
                self.invoke("build")
                self.assertNotIn("waveforms", self.embedded())
                self.assertEqual(self.embedded()["slots"][0]["moments"], slot["moments"])

    def test_timeline_regions_and_audio_only_pins(self):
        slot = self.review_fixture()
        del self.manifest["fps"]
        self.manifest["audit"] = [{"id": "prior", "text": "字太小", "reply": "字号加大"}]
        slot.update(fps=30, poster="still.jpg", keyframe=15, tracks=[{"label": "对白", "src": "sound.wav"}],
                    previous=[{"id": "prior", "topic": "字号", "text": "字太小"}],
                    moments=[{"at": 12, "end": 48, "title": "开场", "box": [0, 15, 35, 85]}],
                    closeups=[{"at": 47, "name": "局部", "rect": [300, 200, 80, 100]}])
        pin = {"src": "sample.mp4", "frame": 47, "track": "对白", "note": "太轻"}
        row = {"id": "S1", "pins": [pin, dict(pin, track="原声", x=0, y=0)]}
        self.assertIn("仅反馈 1", self.invoke(feedback={"decisions": [row]}))
        for bad in ({"track": "未知"}, {"x": 0}, {"frame": 48}, {"src": "still.jpg", "frame": 50}):
            self.invoke(feedback={"decisions": [dict(row, pins=[{**pin, **bad}])]}, ok=False)
        for bad in ({"fps": 0}, {"keyframe": 48}, {"poster": "absent"}, {"tracks": slot["tracks"] * 2},
                    {"tracks": [{"label": "对白", "src": "sound.wav", "at": 48}]}, {"blind": "false"},
                    {"tracks": [{"label": "原声", "src": "sound.wav"}]}, {"previous": True},
                    {"moments": [{"at": 12, "end": 12, "title": "空"}]},
                    {"moments": [{"at": 12, "title": "越界", "box": [80, 80, 25, 10]}]},
                    {"closeups": [{"at": 48, "name": "越界", "rect": [0, 0, 50, 60]}]}):
            with patch.dict(slot, bad):
                self.invoke(ok=False)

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
