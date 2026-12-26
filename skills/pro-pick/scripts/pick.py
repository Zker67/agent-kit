"""Build an offline pro-pick page, or check a manifest and optional feedback."""

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import unquote, urlsplit


TEMPLATE = Path(__file__).resolve().parents[1] / "assets/gallery-template.html"
PLACEHOLDER = '<script id="manifest" type="application/json">'
PRESETS = ("gallery", "screen", "compare", "editorial", "media", "palette", "batch", "approve", "review")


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


def is_review(slot, manifest):
    preset = slot.get("preset", manifest.get("preset"))
    return preset == "review" or (preset in (None, "media", "approve")
                                  and any(k in slot for k in ("frames", "clip", "options")))


def number(value):
    return type(value) is int or (type(value) is float and math.isfinite(value))


def check_review(slot, manifest, directory):
    sid = slot["id"]
    fields(slot, sid, flags=("startStill", "compare", "blind", "spoiler"))
    candidate = slot["candidates"][0]
    require(len(slot["candidates"]) == 1 and candidate["type"] in ("video", "image")
            and not multi(slot, manifest), f"{sid} 评测应为单个视频或图片，使用单选模式")
    require(slot.get("action", manifest.get("action")) != "flag", f"{sid} 评测不支持 flag")
    if candidate["type"] == "video":
        clip = slot.get("clip")
        require(isinstance(clip, list) and len(clip) == 2
                and all(type(n) is int for n in clip) and 0 <= clip[0] < clip[1],
                f"{sid}.clip 应为起止帧数组，包含首帧，不含尾帧")
        require(number(manifest.get("fps")) and manifest["fps"] > 0, "fps 应为正数")
    else:
        require("clip" not in slot, f"{sid}.clip 仅适用于视频")
    if "audio" in slot:
        check_media(slot["audio"], directory, f"{sid}.audio")
    options = slot.get("options", [])
    require(isinstance(options, list) and all(nonempty(o) for o in options)
            and len(set(options)) == len(options), f"{sid}.options 应为不重复的非空文本数组")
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
            require(isinstance(box, list) and len(box) == 5 and all(number(v) for v in box[:4])
                    and nonempty(box[4]) and box[2] > 0 and box[3] > 0
                    and 0 <= box[0] < box[0] + box[2] <= 100
                    and 0 <= box[1] < box[1] + box[3] <= 100,
                    f"{path}.boxes[{j}] 应包含画面内的百分比矩形和说明")


def check_manifest(data, directory):
    fields(data, "manifest", required=("id", "topic"), strings=("understanding",),
           flags=("blind", "spoiler"))
    require(type(data.get("round")) is int and data["round"] > 0, "round 应为正整数")
    require(data.get("review", "sample") in ("sample", "all"), "review 应为 sample 或 all")
    require("preset" not in data or data["preset"] in PRESETS, "preset 不支持")
    require(data.get("action", "pick") in ("pick", "flag"), "action 应为 pick 或 flag")
    slots = indexed(data.get("slots"), "slots")
    require(slots, "slots 不能为空")
    for sid, slot in slots.items():
        fields(slot, sid, required=("name", "scene"), strings=("group", "question", "change"),
               flags=("featured",))
        require(slot.get("action", "pick") in ("pick", "flag"), f"{sid}.action 应为 pick 或 flag")
        require("preset" not in slot or slot["preset"] in PRESETS, f"{sid}.preset 不支持")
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
    if review_ids and "focus" not in data and "main" in data:
        data["focus"] = data["main"]
    focus = data.get("focus", [])
    require(isinstance(focus, list) and all(nonempty(i) for i in focus)
            and len(set(focus)) == len(focus), "focus 应为本轮不重复的 slot ID 数组")
    if not all(i in slots for i in focus):
        # Some older galleries used this field to highlight individual candidates.
        candidate_ids = {c["id"] for slot in slots.values() for c in slot["candidates"]}
        require("review" not in data and set(focus) <= candidate_ids,
                "focus 含本轮不存在的 slot")
        print("提示 已忽略旧版候选 focus，将自动选取代表项。")
        del data["focus"]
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
    stills = {f["src"]: f.get("frame") for f in slot.get("frames", [])}
    if candidate["type"] == "image":
        stills.setdefault(candidate["src"], None)
    for index, pin in enumerate(pins):
        key = f"{path}.pins[{index}]"
        fields(pin, key, required=("src",), strings=("note",))
        require(all(number(pin.get(k)) and 0 <= pin[k] <= 1 for k in ("x", "y")),
                f"{key} 坐标应为 0 到 1 的比例")
        src, n = pin["src"], pin.get("frame")
        if previous and src.startswith("media/") and candidate["src"].startswith("../"):
            src = "../" + src
        if candidate["type"] == "video" and src == candidate["src"]:
            start, end = slot["clip"]
            require(type(n) is int and start <= n < end, f"{key}.frame 不在视频片段内")
        else:
            require((n is None or type(n) is int) and src in stills and n == stills[src],
                    f"{key} 不属于本项画面")
    if not previous and item.get("previousFeedback") is not None:
        check_review_feedback(item["previousFeedback"], slot, previous=True)


def check_decision(sid, item, slot, manifest):
    fields(item, sid, strings=("note",), flags=("more", "issue"))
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
    require(all(nonempty(i) and i in ids for i in chosen), f"{sid}.chosen 含本项以外的候选")
    require(len(chosen) == len(set(chosen)), f"{sid}.chosen 候选重复")
    if is_multi:
        require(len(chosen) <= slot.get("max", len(ids)), f"{sid}.chosen 超过 max")
    issue = item.get("issue", False)
    more = item.get("more", False)
    if is_review(slot, manifest):
        check_review_feedback(item, slot)
        more = more or item.get("verdict") in ("微调", "重做")
        if item.get("verdict") == "保留":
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
    fields(result, "result", strings=("overall",))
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
    counts["跳过"] = len(slots) - len(decisions)
    for sid, decision in decisions.items():
        require(sid in slots, "decisions 含本轮不存在的 slot")
        status = check_decision(sid, decision, slots[sid], manifest)
        counts[status] += 1
        if report and status == "低于 min":
            print(f"提示 {sid} 未达到 min，仅作为偏好参考。")
    if not report:
        return
    print("，".join(f"{key} {value}" for key, value in counts.items()))
    overall = "有" if nonempty(result.get("overall")) else "无"
    print(f"整体意见 {overall}，组意见 {len(notes)}。反馈不授予执行权限。")


def stamp(page):
    digest = hashlib.sha256(page).hexdigest()
    return f"\n<!-- pro-pick build {digest} -->\n".encode()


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
        print(f"第 {manifest['round']} 轮，{len(slots)} 项，{sum(len(s['candidates']) for s in slots.values())} 个候选")
        if args.action == "build":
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
