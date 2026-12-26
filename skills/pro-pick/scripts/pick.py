"""Build an offline pro-pick page, or check a manifest and optional feedback."""

import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import unquote, urlsplit


TEMPLATE = Path(__file__).resolve().parents[1] / "assets/gallery-template.html"
PLACEHOLDER = '<script id="manifest" type="application/json">'
PRESETS = ("gallery", "screen", "compare", "editorial", "media", "palette", "batch", "approve", "review")
VIEW_KEYS = ("src", "baseSrc", "before", "baseBefore")
LEGACY_ANSWERS = {"保留新版": "keep", "还想改": "redo"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def fields(item, path, required=(), strings=(), flags=()):
    require(isinstance(item, dict), f"{path} 应为对象")
    for key in required:
        require(nonempty(item.get(key)), f"{path}.{key} 应为非空字符串")
    for key in strings:
        if key in item:
            require(isinstance(item[key], str), f"{path}.{key} 应为字符串")
    for key in flags:
        if key in item:
            require(isinstance(item[key], bool), f"{path}.{key} 应为布尔值")


def indexed(rows, path, key="id"):
    require(isinstance(rows, list), f"{path} 应为数组")
    result = {}
    for index, item in enumerate(rows):
        fields(item, f"{path}[{index}]", required=(key,))
        require(item[key] not in result, f"{path}[{index}].{key} 重复")
        result[item[key]] = item
    return result


def check_media(src, directory, field):
    require(nonempty(src), f"{field} 缺少媒体路径")
    url = urlsplit(src)
    local = unquote(url.path)
    require(not url.scheme and not url.netloc and not local.startswith("/")
            and local and ":" not in local and "\\" not in local
            and not any(ord(c) < 32 for c in src + local), f"{field} 应为本地相对路径")
    # Later rounds may reuse the first round's media without duplicating files.
    root = directory.parent if re.fullmatch(r"round-[1-9]\d*", directory.name) else directory
    target = (directory / local).resolve()
    require(target.is_relative_to(root), f"{field} 超出本主题目录")
    require(target.is_file(), f"{field} 指向的文件不存在")


def check_candidate(candidate, directory, path):
    fields(candidate, path, required=("type", "label", "source", "license"))
    kind = candidate["type"]
    if kind in ("image", "video", "audio", "html"):
        check_media(candidate.get("src"), directory, f"{path}.src")
    elif kind in ("text", "code"):
        require(isinstance(candidate.get("content"), str), f"{path}.content 应为字符串")
    elif kind == "palette":
        colors = candidate.get("colors")
        require(isinstance(colors, list) and colors and all(nonempty(c) for c in colors),
                f"{path}.colors 应包含色值")
    else:
        raise ValueError(f"{path}.type 不支持")
    variants = candidate.get("variants", {})
    require(isinstance(variants, dict) and all(nonempty(k) for k in variants),
            f"{path}.variants 应为视角名称到媒体路径的映射")
    if "trialSrc" in candidate:
        check_media(candidate["trialSrc"], directory, f"{path}.trialSrc")
        candidate.setdefault("variants", variants).setdefault("试样", candidate["trialSrc"])
    if variants or any(k in candidate for k in VIEW_KEYS[1:]):
        require(kind in ("image", "html"), f"{path} 仅图片或 HTML 支持替换视角")
        for key in VIEW_KEYS[1:]:
            if key in candidate:
                check_media(candidate[key], directory, f"{path}.{key}")
        for label, src in variants.items():
            check_media(src, directory, f"{path}.variants.{label}")


def is_review(slot, manifest):
    preset = slot.get("preset", manifest.get("preset"))
    return preset == "review" or (preset in (None, "media", "approve")
                                  and any(k in slot for k in ("frames", "clip", "options")))


def number(value):
    return type(value) is int or (type(value) is float and math.isfinite(value))


def frame_span(span):
    return (isinstance(span, list) and len(span) == 2 and all(type(n) is int for n in span)
            and 0 <= span[0] < span[1])


def rectangle(box, percent=True):
    return (isinstance(box, list) and len(box) == 4 and all(number(n) for n in box)
            and min(box[:2]) >= 0 and min(box[2:]) > 0
            and (not percent or (box[0] + box[2] <= 100 and box[1] + box[3] <= 100)))


def check_timeline(slot, manifest, directory, candidate):
    sid = slot["id"]
    clip = slot.get("clip")
    require(frame_span(clip), f"{sid}.clip 应为起止帧数组，包含首帧，不含尾帧")
    start, end = clip
    fps = slot.get("fps", manifest.get("fps"))
    require(number(fps) and fps > 0, f"{sid}.fps 应为正数")
    if "frames" in candidate:
        span = candidate["frames"]
        require(frame_span(span) and span[1] - span[0] == end - start,
                f"{sid} 原片帧范围应与 clip 等长")
    if "keyframe" in slot:
        require(type(slot["keyframe"]) is int and start <= slot["keyframe"] < end,
                f"{sid}.keyframe 不在片段内")
    for label, track in indexed(slot.get("tracks", []), f"{sid}.tracks", "label").items():
        require(label != "原声", f"{sid}.tracks 已有默认原声")
        check_media(track.get("src"), directory, f"{sid}.tracks.{label}.src")
        at = track.get("at", start)
        require(type(at) is int and start <= at < end, f"{sid}.tracks.{label}.at 不在片段内")
    for key, label in (("moments", "title"), ("closeups", "name")):
        entries = slot.get(key, [])
        require(isinstance(entries, list), f"{sid}.{key} 应为数组")
        for i, entry in enumerate(entries):
            path = f"{sid}.{key}[{i}]"
            fields(entry, path, required=(label,))
            at = entry.get("at")
            require(type(at) is int and start <= at < end, f"{path}.at 不在片段内")
            if key == "closeups":
                require(rectangle(entry.get("rect"), percent=False), f"{path}.rect 应为像素矩形")
            else:
                stop = entry.get("end", end)
                require(type(stop) is int and at < stop <= end, f"{path}.end 超出片段或早于起点")
                require("box" not in entry or rectangle(entry["box"]), f"{path}.box 应为百分比矩形")


def check_review(slot, manifest, directory):
    sid = slot["id"]
    fields(slot, sid, flags=("startStill", "compare", "spoiler"))
    candidate = slot["candidates"][0]
    require(len(slot["candidates"]) == 1 and candidate["type"] in ("video", "image")
            and not multi(slot, manifest), f"{sid} 评测应为单个视频或图片，使用单选模式")
    require(slot.get("action", manifest.get("action")) != "flag", f"{sid} 评测不支持 flag")
    if candidate["type"] == "video":
        check_timeline(slot, manifest, directory, candidate)
    else:
        for key in ("clip", "moments", "tracks", "closeups", "keyframe", "referenceFor"):
            require(key not in slot, f"{sid}.{key} 仅适用于视频")
    for key in ("audio", "poster"):
        if key in slot:
            check_media(slot[key], directory, f"{sid}.{key}")
    for row in indexed(slot.get("previous", []), f"{sid}.previous").values():
        fields(row, f"{sid}.previous", required=("text",), strings=("topic",))
    options = slot.get("options", [])
    require(isinstance(options, list) and all(nonempty(o) for o in options)
            and len(set(options)) == len(options), f"{sid}.options 应为不重复的非空文本数组")
    if set(options) == set(LEGACY_ANSWERS):
        slot.setdefault("answerActions", LEGACY_ANSWERS.copy())
    actions = slot.get("answerActions", {})
    require(isinstance(actions, dict) and all(k in options and v in ("keep", "redo")
                                             for k, v in actions.items()),
            f"{sid}.answerActions 应将已有选项映射到 keep 或 redo")
    frames = slot.get("frames", [])
    require(isinstance(frames, list), f"{sid}.frames 应为数组")
    seen = set()
    for index, frame in enumerate(frames):
        path = f"{sid}.frames[{index}]"
        fields(frame, path, required=("label", "src"))
        require(frame["src"] not in seen, f"{path}.src 重复")
        seen.add(frame["src"])
        check_media(frame["src"], directory, f"{path}.src")
        # Stills may come from a separate recording or be standalone screenshots.
        n = frame.get("frame")
        require(n is None or (type(n) is int and n >= 0), f"{path}.frame 应为非负整数或 null")
        boxes = frame.get("boxes", [])
        require(isinstance(boxes, list), f"{path}.boxes 应为数组")
        for j, box in enumerate(boxes):
            require(isinstance(box, list) and len(box) == 5 and rectangle(box[:4]) and nonempty(box[4]),
                    f"{path}.boxes[{j}] 应包含画面内的百分比矩形和说明")


def check_references(data, slots, review_ids, directory):
    def source(slot):
        return (directory / unquote(urlsplit(slot["candidates"][0]["src"]).path)).resolve()

    paired = set()
    for sid, ref in slots.items():
        if "referenceFor" not in ref:
            continue
        target = ref["referenceFor"]
        require(sid in review_ids and target in review_ids and "referenceFor" not in slots[target]
                and target not in paired, f"{sid}.referenceFor 应指向未配对的评测主项")
        primary = slots[target]
        require("clip" in primary and ref.get("group") == primary.get("group")
                and ref.get("fps", data.get("fps")) == primary.get("fps", data.get("fps"))
                and ref["clip"][1] - ref["clip"][0] == primary["clip"][1] - primary["clip"][0],
                f"{sid}.referenceFor 需要同组、同帧率、等长的视频")
        require(not ref.get("options"), f"{sid} 参考视频不单独回答")
        require(source(primary) != source(ref), f"{sid} 参考视频与主视频不能是同一文件")
        paired.add(target)


def check_manifest(data, directory):
    fields(data, "manifest", required=("id", "topic"), strings=("understanding", "intent"),
           flags=("blind", "spoiler"))
    require(type(data.get("round")) is int and data["round"] > 0, "round 应为正整数")
    require(data.get("review", "sample") in ("sample", "all"), "review 应为 sample 或 all")
    require("preset" not in data or data["preset"] in PRESETS, "preset 不支持")
    require(data.get("action", "pick") in ("pick", "flag"), "action 应为 pick 或 flag")
    # Historical batch pages described the negative selection only in their intent.
    negative_batch = "action" not in data and re.match(
        r"^(选出|标记)(.*?后)?(仍)?需(要)?(修正|调整|修改|修复|改进|优化)的", data.get("intent", "").strip())
    labels = data.get("viewLabels", {})
    require(isinstance(labels, dict) and all(k in VIEW_KEYS and nonempty(v) for k, v in labels.items()),
            "viewLabels 应为视角字段到名称的映射")
    for row in indexed(data.get("audit", []), "audit").values():
        fields(row, "audit", required=("text", "reply"), strings=("name", "group"))
    slots = indexed(data.get("slots"), "slots")
    require(slots, "slots 不能为空")
    for sid, slot in slots.items():
        fields(slot, sid, required=("name", "scene"), strings=("group", "question", "change", "referenceFor"),
               flags=("featured", "fullText", "blind"))
        require(slot.get("action", "pick") in ("pick", "flag"), f"{sid}.action 应为 pick 或 flag")
        require("preset" not in slot or slot["preset"] in PRESETS, f"{sid}.preset 不支持")
        if negative_batch and slot.get("preset", data.get("preset")) == "batch":
            slot.setdefault("action", "flag")
        candidates = indexed(slot.get("candidates"), f"{sid}.candidates")
        require(candidates, f"{sid}.candidates 不能为空")
        for cid, candidate in candidates.items():
            check_candidate(candidate, directory, f"{sid}/{cid}")
        require("mode" not in slot or slot["mode"] in ("single", "multi"), f"{sid}.mode 不支持")
        if is_review(slot, data):
            check_review(slot, data, directory)
        if multi(slot, data):
            low = slot.get("min", 0)
            high = slot.get("max", len(candidates))
            require(type(low) is int and type(high) is int and 0 <= low <= high and high > 0
                    and low <= len(candidates), f"{sid} 多选上下限无效")
    review_ids = {sid for sid, slot in slots.items() if is_review(slot, data)}
    check_references(data, slots, review_ids, directory)
    if review_ids and "focus" not in data and "main" in data:
        data["focus"] = data["main"]
    focus = data.get("focus", [])
    require(isinstance(focus, list) and all(nonempty(i) for i in focus)
            and len(set(focus)) == len(focus), "focus 应为本轮不重复的 slot ID 数组")
    candidate_ids = {c["id"] for slot in slots.values() for c in slot["candidates"]}
    if not all(i in slots for i in focus):
        # Some older galleries used this field to highlight individual candidates.
        require("review" not in data and "candidateFocus" not in data and set(focus) <= candidate_ids,
                "focus 含本轮不存在的 slot")
        data["candidateFocus"] = data.pop("focus")
    else:
        require(not any("referenceFor" in slots[i] for i in focus), "focus 应指向评测主项")
    for key in ("candidateFocus", "flagged", "similar", "tired", "refined"):
        ids = data.get(key, [])
        require(isinstance(ids, list) and all(nonempty(i) and i in candidate_ids for i in ids)
                and len(ids) == len(set(ids)), f"{key} 应为本轮不重复的候选 ID 数组")
    if review_ids and "previous" in data:
        prior = data["previous"]
        fields(prior, "previous")
        require(type(prior.get("round")) is int and 0 < prior["round"] < data["round"],
                "previous.round 应为先前轮次")
        require(prior.get("id", data["id"]) == data["id"], "previous.id 不属于本主题")
        for sid, row in indexed(prior.get("decisions"), "previous.decisions").items():
            require(sid in review_ids, "previous.decisions 含未知评测项")
            check_review_feedback(row, slots[sid], previous=True)
    if "initialFeedback" in data:
        check_result(data["initialFeedback"], data, slots, report=False)
    return slots


def multi(slot, manifest):
    preset = slot.get("preset", manifest.get("preset"))
    return slot.get("mode", "multi" if preset == "batch" else "single") == "multi"


def check_review_feedback(item, slot, previous=False):
    sid = slot["id"]
    path = f"{sid}.previousFeedback" if previous else sid
    fields(item, path, strings=("note", "interpretation"),
           flags=("priority", "reviewed", "changed", "more", "issue"))
    require(item.get("id") == sid, f"{path}.id 与当前项不符")
    answer = item.get("answer")
    # The question and its answers may have been revised since the prior round.
    require(answer is None or (nonempty(answer) and (previous or answer in slot.get("options", []))),
            f"{path}.answer 不在选项中")
    verdict = item.get("verdict")
    require(verdict in (None, "保留", "微调", "重做", "再看"), f"{path}.verdict 无效")
    require(not item.get("chosen") or verdict in (None, "保留"), f"{path}.verdict 与 chosen 冲突")
    require(not item.get("more") or verdict in (None, "微调", "重做"), f"{path}.verdict 与 more 冲突")
    if item.get("chosen") or verdict == "保留":
        require(not item.get("issue") and not item.get("more"), f"{path} 保留与问题或重做冲突")
    pins = item.get("pins", [])
    require(isinstance(pins, list) and len(pins) <= 50, f"{path}.pins 应为最多 50 个标记的数组")
    candidate = slot["candidates"][0]
    if not previous:
        for key, expected in (("referenceFor", slot.get("referenceFor")), ("media", candidate["src"]),
                              ("clipFrames", slot.get("clip")), ("sourceFrames", candidate.get("frames"))):
            require(key not in item or item[key] == expected, f"{path}.{key} 与清单不符")
        if "referenceFor" in slot:
            require(not any(item.get(k) for k in ("chosen", "more", "verdict", "issue", "answer")),
                    f"{path} 参考视频不能单独作答")
    stills = {f["src"]: f.get("frame") for f in slot.get("frames", [])}
    if candidate["type"] == "image":
        stills.setdefault(candidate["src"], None)
    for index, pin in enumerate(pins):
        key = f"{path}.pins[{index}]"
        fields(pin, key, required=("src",), strings=("note",))
        for field in ("candidate", "side"):
            expected = candidate["id" if field == "candidate" else "label"]
            require(pin.get(field, expected) == expected, f"{key}.{field} 与画面不符")
        order = pin.get("order", index)
        require(type(order) is int and order >= 0, f"{key}.order 应为非负整数")
        if "track" not in pin or "x" in pin or "y" in pin:
            require(all(number(pin.get(k)) and 0 <= pin[k] <= 1 for k in ("x", "y")),
                    f"{key} 坐标应为 0 到 1 的比例")
        src, n = pin["src"], pin.get("frame")
        if previous and src.startswith("media/") and candidate["src"].startswith("../"):
            src = "../" + src
        if candidate["type"] == "video" and src == candidate["src"]:
            start, end = slot["clip"]
            require(type(n) is int and start <= n < end, f"{key}.frame 不在视频片段内")
            if "sourceFrame" in pin:
                original = candidate.get("frames", slot["clip"])[0] + n - start
                require(type(pin["sourceFrame"]) is int and pin["sourceFrame"] == original,
                        f"{key}.sourceFrame 与原片帧号不符")
            if "track" in pin:
                tracks = ["原声"] + [track["label"] for track in slot.get("tracks", [])]
                require(pin["track"] in tracks, f"{key}.track 不属于本项音轨")
        else:
            require("track" not in pin and "sourceFrame" not in pin, f"{key} 音轨和原帧仅用于视频")
            require((n is None or type(n) is int) and src in stills and n == stills[src],
                    f"{key} 不属于本项画面")
    if not previous and item.get("previousFeedback") is not None:
        check_review_feedback(item["previousFeedback"], slot, previous=True)


def check_decision(sid, item, slot, manifest):
    fields(item, sid, strings=("note",), flags=("more", "issue", "reviewed", "changed"))
    is_multi = multi(slot, manifest)
    chosen = item.get("chosen")
    if chosen is None:
        chosen = []
    elif is_multi:
        require(isinstance(chosen, list), f"{sid}.chosen 多选应为数组")
    else:
        require(nonempty(chosen), f"{sid}.chosen 单选应为一个候选 ID")
        chosen = [chosen]
    ids = {c["id"] for c in slot["candidates"]}
    views = item.get("views", {})
    require(isinstance(views, dict) and all(k in ids and nonempty(v) for k, v in views.items()),
            f"{sid}.views 应为本项候选 ID 到视角说明的映射")
    require(all(nonempty(i) and i in ids for i in chosen), f"{sid}.chosen 含本项以外的候选")
    require(len(chosen) == len(set(chosen)), f"{sid}.chosen 候选重复")
    if is_multi:
        require(len(chosen) <= slot.get("max", len(ids)), f"{sid}.chosen 超过 max")
    issue = item.get("issue", False)
    more = item.get("more", False)
    if is_review(slot, manifest):
        check_review_feedback(item, slot)
        action = slot.get("answerActions", {}).get(item.get("answer"))
        verdict = item.get("verdict")
        if action == "keep":
            require(not issue and verdict in (None, "保留"), f"{sid}.answer 与处理动作冲突")
        elif action == "redo":
            require(verdict in (None, "重做"), f"{sid}.answer 与处理动作冲突")
        more = more or verdict in ("微调", "重做") or action == "redo"
        if verdict == "保留" or action == "keep":
            chosen = [slot["candidates"][0]["id"]]
    else:
        require(not any(item.get(k) for k in ("answer", "verdict", "priority", "pins")),
                f"{sid} 评测反馈需要对应的 review 清单")
    require(not (more and (chosen or issue)), f"{sid}.more 不能同时选中或标问题")
    annotations = indexed(item.get("candidateNotes", []), f"{sid}.candidateNotes")
    for cid, entry in annotations.items():
        require(cid in ids, f"{sid}.candidateNotes 含本项以外的候选")
        fields(entry, f"{sid}/{cid}", strings=("note",), flags=("issue",))
        require(entry.get("issue") or nonempty(entry.get("note")), f"{sid}/{cid} 缺少反馈")
        require(not (entry.get("issue") and cid in chosen), f"{sid}/{cid} 已标问题，不能同时选中")
    if issue or (chosen and slot.get("action", manifest.get("action")) == "flag"):
        return "问题"
    if more:
        return "再找"
    if chosen or item.get("answer") or item.get("verdict") == "保留":
        return "低于 min" if is_multi and len(chosen) < slot.get("min", 0) else "选择"
    if any(row.get("issue") for row in annotations.values()):
        return "问题"
    if (annotations or nonempty(item.get("note")) or item.get("verdict") == "再看"
            or item.get("priority") or item.get("pins")):
        return "仅反馈"
    return "跳过"


def check_result(result, manifest, slots, report=True):
    fields(result, "result", strings=("overall", "intent"))
    require(result.get("id") == manifest["id"], "结果不属于本主题，请核对 id")
    require(type(result.get("round")) is int and result["round"] == manifest["round"],
            "结果不属于本轮，请核对 round")
    groups = {s.get("group") for s in slots.values()}
    notes = indexed(result.get("groupNotes", []), "groupNotes", "group")
    for group, entry in notes.items():
        require(group in groups, "groupNotes 含本轮不存在的组")
        fields(entry, "groupNotes", required=("note",))
    decisions = indexed(result.get("decisions"), "decisions")
    counts = {name: 0 for name in ("选择", "问题", "再找", "仅反馈", "低于 min", "跳过")}
    statuses = {sid: "跳过" for sid, slot in slots.items() if "referenceFor" not in slot}
    for sid, decision in decisions.items():
        require(sid in slots, "decisions 含本轮不存在的 slot")
        status = check_decision(sid, decision, slots[sid], manifest)
        primary = slots[sid].get("referenceFor", sid)
        if statuses[primary] == "跳过" or (sid == primary and status != "跳过"):
            statuses[primary] = status
        if report and status == "低于 min":
            print(f"提示 {sid} 未达到 min，仅作为偏好参考。")
    if not report:
        return
    for status in statuses.values():
        counts[status] += 1
    print("，".join(f"{key} {value}" for key, value in counts.items()))
    overall = "有" if nonempty(result.get("overall")) else "无"
    print(f"整体意见 {overall}，组意见 {len(notes)}。反馈不授予执行权限。")


def stamp(page):
    digest = hashlib.sha256(page).hexdigest()
    return f"\n<!-- pro-pick build {digest} -->\n".encode()


def waveform(ffmpeg, path, start, duration):
    # Keep short tracks aligned to the clip instead of stretching them to fill it.
    rate = 8000
    if not 0 < duration <= 1800:
        return None
    try:
        pcm = subprocess.run([
            ffmpeg, "-nostdin", "-v", "error", "-protocol_whitelist", "file",
            "-format_whitelist", "mov,matroska,webm,mp3,wav,ogg,flac,aac,avi",
            "-ss", str(start), "-i", str(path), "-t", str(duration), "-map", "0:a:0",
            "-ac", "1", "-ar", str(rate), "-f", "u8", "pipe:1",
        ], check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=15,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    if not pcm:
        return None
    samples = max(1, round(duration * rate))
    count = min(1024, samples)
    levels = pcm.translate(bytes(abs(n - 128) for n in range(256)))
    return [max(levels[i*samples//count:(i+1)*samples//count], default=0) for i in range(count)]


def review_waves(manifest, directory):
    waves = {}
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return waves
    for slot in manifest["slots"]:
        if not is_review(slot, manifest) or "clip" not in slot or slot.get("referenceFor"):
            continue
        if not (slot.get("tracks") or slot.get("moments")) or slot.get("blind", manifest.get("blind")):
            continue
        first, end = slot["clip"]
        fps = slot.get("fps", manifest.get("fps"))
        tracks = [slot["candidates"][0], *slot.get("tracks", [])]
        peaks = [waveform(ffmpeg, directory / unquote(urlsplit(track["src"]).path),
                          first / fps, (end - first) / fps) for track in tracks]
        if any(peaks):
            waves[slot["id"]] = peaks
    return waves


def build(manifest, directory, force):
    target = directory / "index.html"
    require(not target.is_symlink(), "不写入符号链接 index.html")
    if target.exists() and not force:
        previous = target.read_bytes()
        body = previous[:-len(stamp(b""))]
        require(previous == body + stamp(body), "已有自定义 index.html，确认可以覆盖后再加 --force")
    template = TEMPLATE.read_text(encoding="utf-8")
    require(template.count(PLACEHOLDER) == 1, "模板应有且只有一个 manifest 标签")
    prefix, _, tail = template.partition(PLACEHOLDER)
    _, closing, suffix = tail.partition("</script>")
    require(closing, "模板 manifest 标签未闭合")
    # Escape every '<', including mixed-case HTML end tags and comment openers.
    if "initialFeedback" in manifest:
        initial = json.dumps(manifest["initialFeedback"], sort_keys=True).encode()
        manifest = dict(manifest, feedbackRevision=hashlib.sha256(initial).hexdigest())
    waves = review_waves(manifest, directory)
    if waves:
        manifest = dict(manifest, waveforms=waves)
    payload = json.dumps(manifest, ensure_ascii=False, allow_nan=False).replace("<", r"\u003c")
    body = f"{prefix}{PLACEHOLDER}\n{payload}\n{closing}{suffix}".encode()
    temp = NamedTemporaryFile(dir=directory, delete=False)
    pending = Path(temp.name)
    try:
        with temp:
            temp.write(body + stamp(body))
        pending.replace(target)
    finally:
        pending.unlink(missing_ok=True)


def unique_keys(pairs):
    obj = dict(pairs)
    require(len(pairs) == len(obj), "JSON 对象中有重复字段")
    return obj


def reject_constant(_):
    raise ValueError("JSON 不支持非有限数值")


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys,
                          parse_constant=reject_constant)
    except json.JSONDecodeError as error:
        raise ValueError(f"{path.name} 第 {error.lineno} 行第 {error.colno} 列 JSON 无效") from error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    build_cmd = commands.add_parser("build", help="校验并生成同目录的 index.html")
    build_cmd.add_argument("manifest", type=Path)
    build_cmd.add_argument("--feedback", type=Path, help="嵌入同主题、同轮的已有反馈")
    build_cmd.add_argument("--force", action="store_true", help="覆盖已有的自定义页面")
    check_cmd = commands.add_parser("check", help="只读核对清单和可选的反馈")
    check_cmd.add_argument("manifest", type=Path)
    check_cmd.add_argument("result", nargs="?", type=Path)
    args = parser.parse_args()
    try:
        directory = args.manifest.parent.resolve()
        manifest = read_json(args.manifest)
        slots = check_manifest(manifest, directory)
        questions = [s for s in slots.values() if "referenceFor" not in s]
        print(f"第 {manifest['round']} 轮，{len(questions)} 项，{sum(len(s['candidates']) for s in questions)} 个候选")
        if args.action == "build":
            missing = [s["id"] for s in questions
                       if not s.get("blind", manifest.get("blind"))
                       and (s.get("options") if is_review(s, manifest) else len(s["candidates"]) > 1)
                       and not nonempty(s.get("suggestion"))]
            if missing:
                examples = "、".join(missing[:5]) + ("…" if len(missing) > 5 else "")
                print(f"提示：{len(missing)} 道非盲选题缺少 AI 建议（{examples}），请核对推荐项和理由。")
            require(args.manifest.name.lower() != "index.html", "不能覆盖输入清单")
            if args.feedback is not None:
                require(args.feedback.resolve() != directory / "index.html", "不能覆盖输入反馈")
                feedback = read_json(args.feedback)
                check_result(feedback, manifest, slots)
                manifest["initialFeedback"] = feedback
            build(manifest, directory, args.force)
            print("已生成同目录的 index.html")
        elif args.result:
            check_result(read_json(args.result), manifest, slots)
    except (OSError, ValueError, RuntimeError) as error:
        message = error.strerror if isinstance(error, OSError) else str(error)
        print(f"检查失败：{message}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
