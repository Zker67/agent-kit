"""Scan Claude Code sessions and append reviewed custom titles."""
import argparse
from collections import Counter, deque
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import tempfile
import time

HOME = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
ROOT = HOME / "projects"
TYPES = "功能 设计 修复 优化 发布 探索 文档 研究".split()
STANDARD = re.compile(r"^\d{4}｜(" + "|".join(TYPES) + r")｜\S")
SHANGHAI = timezone(timedelta(hours=8))
INJECTED = ("<system-reminder", "<command-", "<local-command", "<user-memory",
            "<budget", "<task-notification", "Caveat:", "Base directory for this skill:")


def excerpt(record):
    content = record.get("message", {}).get("content")
    if isinstance(content, list):
        content = " ".join(b.get("text", "") for b in content
                           if isinstance(b, dict) and b.get("type") == "text")
    return content.strip() if isinstance(content, str) else ""


def inspect_session(path):
    users, replies = [], deque(maxlen=3)
    created = custom = ai = None
    prompt = ""
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("isSidechain"):
                continue
            kind = row.get("type")
            created = created or row.get("timestamp")
            if kind == "custom-title":
                custom = row.get("customTitle")
            elif kind == "ai-title":
                ai = row.get("aiTitle")
            elif kind == "last-prompt":
                prompt = (row.get("lastPrompt") or "")[:400]
            elif kind in ("user", "assistant"):
                if row.get("sessionId") and row["sessionId"] != path.stem:
                    continue
                text = excerpt(row)
                if not text or text.startswith(INJECTED):
                    continue
                if kind == "assistant":
                    replies.append(text[:400])
                elif len(users) < 12:
                    users.append(text[:600])
    date = datetime.fromtimestamp(path.stat().st_mtime, SHANGHAI)
    if created:
        date = datetime.fromisoformat(created.replace("Z", "+00:00")).astimezone(SHANGHAI)
    return dict(old=custom or ai, mmdd=date.strftime("%m%d"), users=users,
                tail_assist=list(replies), last_prompt=prompt)


def eligible(path):
    if (path.parent.parent != ROOT or path.parent.name == "subagents"
            or path.resolve() != ROOT.resolve() / path.parent.name / path.name
            or path.suffix != ".jsonl" or not path.is_file()):
        raise ValueError("非顶层会话")
    if path.stem in (os.getenv("CLAUDE_CODE_SESSION_ID"), os.getenv("CLAUDE_SESSION_ID"),
                     os.getenv("SESSION_ID")):
        raise ValueError("当前会话")
    stat = path.stat()
    age = time.time() - stat.st_mtime
    if not 900 <= age <= 48 * 3600:
        raise ValueError("活跃或超出时间范围")
    return [stat.st_mtime_ns, stat.st_size]


def save(path, data):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)


def scan():
    if not ROOT.is_dir():
        raise FileNotFoundError(ROOT)
    candidates, skipped = [], Counter()
    for path in ROOT.glob("*/*.jsonl"):
        try:
            stamp = eligible(path)
        except ValueError:
            continue
        try:
            info = inspect_session(path)
            if STANDARD.match(info["old"] or ""):
                skipped["已有规范标题"] += 1
            elif not (info["users"] or info["last_prompt"]):
                skipped["缺少用户内容"] += 1
            else:
                candidates.append(dict(path=str(path.relative_to(ROOT)), stamp=stamp, **info))
        except (OSError, ValueError, TypeError, AttributeError):
            skipped["读取失败"] += 1
    runs = HOME / "agent-kit" / "runs" / "daily-session-titles"
    runs.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(dir=runs))
    inventory = folder / "candidates.json"
    save(inventory, [dict(id=i, **item) for i, item in enumerate(candidates)])
    return dict(inventory=str(inventory), candidates=len(candidates), skipped=skipped)


def apply(inventory, write):
    items = json.loads(inventory.read_text(encoding="utf-8"))
    decisions = json.loads(inventory.with_name("decisions.json").read_text(encoding="utf-8-sig"))
    if (not isinstance(decisions, list) or len(decisions) != len(items)
            or any(type(d.get("id")) is not int or d["id"] != i for i, d in enumerate(decisions))):
        raise ValueError("决策须按候选顺序逐条列出")
    changes, skipped, counts = [], Counter(), Counter()
    for item, decision in zip(items, decisions):
        if decision.get("unclear") is True:
            skipped["主题不明"] += 1
            continue
        kind, topic = decision.get("type"), decision.get("topic")
        if (kind not in TYPES or not isinstance(topic, str) or not topic.strip()
                or not topic.isprintable() or re.search(r"[｜/\\]", topic)):
            raise ValueError("类型或主题无效")
        path = ROOT / item["path"]
        if eligible(path) != item["stamp"]:
            raise ValueError("会话已变化，请重新扫描")
        info = inspect_session(path)
        if STANDARD.match(info["old"] or "") or info["old"] != item["old"]:
            raise ValueError("标题已变化，请重新扫描")
        title = f'{info["mmdd"]}｜{kind}｜{topic.strip()}'
        changes.append(dict(path=item["path"], old=info["old"], new=title, stamp=item["stamp"]))
        counts[kind] += 1
    if write and changes:
        save(inventory.with_name("backup.json"), changes)
        for change in changes:
            path = ROOT / change["path"]
            if eligible(path) != change["stamp"]:
                raise ValueError("会话已变化，请重新扫描")
            row = dict(type="custom-title", customTitle=change["new"], sessionId=path.stem)
            with path.open("a+b") as stream:
                stream.seek(-1, os.SEEK_END)
                prefix = b"" if stream.read(1) == b"\n" else b"\n"
                stream.write(prefix + json.dumps(row, ensure_ascii=False).encode() + b"\n")
            if inspect_session(path)["old"] != change["new"]:
                raise RuntimeError("写入核验失败")
    return dict(applied=write, counts=counts, skipped=skipped)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("scan")
    action = commands.add_parser("apply")
    action.add_argument("inventory", type=Path)
    action.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    result = scan() if args.command == "scan" else apply(args.inventory, args.apply)
    print(json.dumps(result, ensure_ascii=False))
