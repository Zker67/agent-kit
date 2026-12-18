"""Daily Codex title maintenance. Only thread/name/set can mutate threads.

scan -> agent writes decisions.json -> apply; context shows additional messages.
Runtime files are stored under CODEX_HOME/agent-kit/runs/, never in Codex session/index/database files.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime, timedelta, timezone

SHANGHAI = timezone(timedelta(hours=8), "Asia/Shanghai")
TYPES = ("功能", "设计", "修复", "优化", "发布", "探索", "文档", "研究")
STANDARD = re.compile(r"[0-9]{4}｜(?:" + "|".join(TYPES) + r")｜[^｜\r\n]*[^\s｜][^｜\r\n]*")
ALLOWED = {"initialize", "thread/list", "thread/read", "thread/turns/list", "thread/name/set"}
HOME = Path(os.getenv("CODEX_HOME") or Path.home() / ".codex").expanduser()
DEFAULT_WORK = HOME / "agent-kit" / "runs" / "daily-thread-titles"


def current_thread_id():
    return os.getenv("CODEX_THREAD_ID") or os.getenv("CODEX_SESSION_ID")


def dump(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def is_standard(name):
    return isinstance(name, str) and STANDARD.fullmatch(name) is not None


def created(thread):
    # Current app-server contract: createdAt is Unix seconds, not milliseconds.
    value = thread.get("createdAt")
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError("createdAt 缺失或不符合官方 Unix 秒合同")
    try:
        return datetime.fromtimestamp(value, SHANGHAI)
    except (ValueError, OverflowError, OSError) as exc:
        raise ValueError("createdAt 无效") from exc


def updated(thread):
    value = thread.get("updatedAt")
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError("updatedAt 缺失或不符合官方 Unix 秒合同")
    try:
        return datetime.fromtimestamp(value, SHANGHAI)
    except (ValueError, OverflowError, OSError) as exc:
        raise ValueError("updatedAt 无效") from exc


def hidden(thread, meta=None):
    for data in (thread, meta or {}):
        if any(data.get(key) for key in ("parentThreadId", "parent_thread_id", "forkedFromId", "forked_from_id")):
            return True
        source = data.get("sourceKind", data.get("source", ""))
        if isinstance(source, dict) and "subAgent" in source:
            return True
        if isinstance(source, str) and source.startswith("subAgent"):
            return True
    return False


def stable_state(thread):
    # updatedAt/status can change while a user works; never claim invisible UI fields were checked.
    keys = ("createdAt", "cwd", "modelProvider", "source", "forkedFromId", "parentThreadId",
            "threadSource", "projectId", "archived", "pinned", "path")
    return {key: thread[key] for key in keys if key in thread}


def find_codex(explicit=None):
    if explicit:
        return str(Path(explicit).resolve())
    app_bin = Path(os.getenv("LOCALAPPDATA", "")) / "OpenAI" / "Codex" / "bin"
    # The unversioned binary can survive an app update and use an older DB contract.
    # Prefer the runtime actually used by Desktop, then the newest installed runtime.
    if os.name == "nt":
        try:
            result = subprocess.run([
                "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                "Get-CimInstance Win32_Process -Filter \"Name='codex.exe'\" | "
                "Select-Object -ExpandProperty ExecutablePath -Unique"
            ], capture_output=True, text=True, timeout=10, check=True)
            running = {Path(line.strip()) for line in result.stdout.splitlines() if line.strip()}
            running = {p for p in running if p.is_file() and app_bin in p.parents}
            if len(running) == 1:
                return str(running.pop())
            if len(running) > 1:
                raise RuntimeError("检测到多个桌面 Codex 运行版本，请用 --codex 明确指定")
        except (OSError, subprocess.SubprocessError):
            pass
    installed = list(app_bin.glob("*/codex.exe"))
    if installed:
        return str(max(installed, key=lambda p: p.stat().st_mtime_ns))
    app = app_bin / "codex.exe"
    if app.is_file():
        return str(app)
    executable = shutil.which("codex.exe") or shutil.which("codex")
    if not executable:
        raise RuntimeError("找不到官方 codex 可执行文件")
    return executable


class RPC:
    def __init__(self, executable):
        self.proc = subprocess.Popen([executable, "app-server", "--listen", "stdio://"],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, text=True, encoding="utf-8", bufsize=1)
        self.messages = queue.Queue()
        self.serial = 0
        def reader():
            try:
                for line in self.proc.stdout:
                    try:
                        self.messages.put(json.loads(line))
                    except json.JSONDecodeError:
                        continue
            finally:
                self.messages.put(None)
        threading.Thread(target=reader, daemon=True).start()
        try:
            self.call("initialize", {"clientInfo": {"name": "daily_thread_titles", "version": "1.0"},
                                      "capabilities": {"experimentalApi": True}})
            self.proc.stdin.write(json.dumps({"method": "initialized", "params": {}}) + "\n")
            self.proc.stdin.flush()
        except Exception:
            self.close()
            raise

    def call(self, method, params):
        if method not in ALLOWED:
            raise ValueError("脚本禁止此 RPC 方法: " + method)
        self.serial += 1
        request_id = self.serial
        self.proc.stdin.write(json.dumps({"id": request_id, "method": method, "params": params}) + "\n")
        self.proc.stdin.flush()
        deadline = time.monotonic() + 45
        while True:
            try:
                message = self.messages.get(timeout=max(0.01, deadline - time.monotonic()))
            except queue.Empty as exc:
                raise RuntimeError("RPC 超时: " + method) from exc
            if message is None:
                raise RuntimeError("app-server 已退出")
            if message.get("id") != request_id:
                continue
            if "error" in message:
                raise RuntimeError(json.dumps(message["error"], ensure_ascii=False))
            return message["result"]

    def read(self, thread_id, turns=False):
        thread = self.call("thread/read", {"threadId": thread_id, "includeTurns": turns})["thread"]
        if thread.get("id") != thread_id:
            raise RuntimeError("thread/read 返回了不同 threadId")
        return thread

    def close(self):
        if self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait(timeout=5)


def protocol(executable, directory):
    schema_dir = directory / "schema"
    subprocess.run([executable, "app-server", "generate-json-schema", "--experimental", "--out", str(schema_dir)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=45)
    listing = load(schema_dir / "v2" / "ThreadListParams.json")
    if "useStateDbOnly" not in listing["properties"]:
        raise RuntimeError("当前版本无法禁用 thread/list 的隐式索引修复，停止盘点")
    kinds = listing["definitions"]["ThreadSourceKind"]["enum"]
    contract = load(schema_dir / "v2" / "ThreadReadResponse.json")
    description = contract["definitions"]["Thread"]["properties"]["createdAt"].get("description", "")
    if "in seconds" not in description:
        raise RuntimeError("createdAt 时间单位合同变化，停止盘点")
    requests = load(schema_dir / "ClientRequest.json")
    if "thread/name/set" not in json.dumps(requests):
        raise RuntimeError("当前版本未提供标题写入方法")
    return kinds


def list_threads(rpc, start, kinds):
    found = {}
    for archived in (False, True):
        cursor, cursors, last = None, set(), None
        while True:
            result = rpc.call("thread/list", {"archived": archived, "sortKey": "updated_at",
                "sortDirection": "desc", "sourceKinds": kinds, "modelProviders": [],
                "limit": 100, "cursor": cursor, "useStateDbOnly": True})
            older = False
            for thread in result["data"]:
                try:
                    stamp = updated(thread)
                except ValueError:
                    found[thread["id"]] = {"listed": thread, "archived": archived}
                    continue
                if last is not None and stamp > last:
                    raise RuntimeError("thread/list 未按 updated_at 降序")
                last = stamp
                if start is not None and stamp < start:
                    older = True
                else:
                    found[thread["id"]] = {"listed": thread, "archived": archived}
            next_cursor = result.get("nextCursor")
            if older or not next_cursor:
                break
            if next_cursor in cursors:
                raise RuntimeError("thread/list 分页 cursor 重复")
            cursors.add(next_cursor)
            cursor = next_cursor
    return found


def session_candidates(updated_since):
    # A recently updated session can have been created years ago.
    paths = (path for root in (HOME / "sessions", HOME / "archived_sessions")
             if root.exists() for path in root.rglob("rollout-*.jsonl"))
    found = {}
    for path in paths:
        # File mtime only discovers old sessions with recent activity. Eligibility
        # always comes from official thread.updatedAt, never filesystem dates.
        if path.stat().st_mtime < updated_since.timestamp():
            continue
        with path.open(encoding="utf-8-sig") as stream:
            first_line = stream.readline(2_000_000)
        try:
            record = json.loads(first_line)
        except json.JSONDecodeError:
            # Filenames may identify a candidate, but never supply its creation date.
            match = re.search(r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\.jsonl$", path.name)
            if not match:
                raise RuntimeError("无法识别损坏会话的 threadId: " + path.name)
            found[match.group(1)] = {"meta": {}, "archived": "archived_sessions" in path.parts}
            continue
        if record.get("type") != "session_meta" or not record.get("payload", {}).get("id"):
            raise RuntimeError("无法读取 session_meta: " + path.name)
        meta = record["payload"]
        found[meta["id"]] = {"meta": meta, "archived": "archived_sessions" in path.parts}
    return found


def task_text(text):
    if text.lstrip().startswith(("# AGENTS.md instructions", "<external_codex_apps_open_page>", "<environment_context>",
                                "<recommended_plugins>", "<turn_aborted>", "<skills_instructions>",
                                "<codex_internal_context", "<in-app-browser-context")):
        return ""
    if "## My request:" in text:
        text = text.split("## My request:", 1)[1]
        text = re.sub(r"<image\b[^>]*>.*?</image>", "", text, flags=re.DOTALL)
    return text.strip()


def messages(thread):
    output = []
    for turn in thread.get("turns", []):
        for item in turn.get("items", []):
            kind = item.get("type")
            if kind == "userMessage":
                text = "\n".join(part.get("text", "") for part in item.get("content", []) if part.get("type") == "text")
                text = task_text(text)
                if text:
                    output.append({"role": "user", "text": text})
            elif kind == "agentMessage" and item.get("phase") in (None, "final_answer"):
                output.append({"role": "assistant", "text": item.get("text", "")})
    return output


def history(rpc, thread_id):
    thread = rpc.read(thread_id, turns=True)
    output = messages(thread)
    if output:
        return output
    cursor, seen, turns = None, set(), []
    while True:
        page = rpc.call("thread/turns/list", {"threadId": thread_id, "itemsView": "full",
                                             "sortDirection": "asc", "limit": 100, "cursor": cursor})
        turns.extend(page["data"])
        cursor = page.get("nextCursor")
        if not cursor:
            break
        if cursor in seen:
            raise RuntimeError("对话内容分页 cursor 重复")
        seen.add(cursor)
    output = messages({"turns": turns})
    if output or not thread.get("path"):
        return output
    # Some desktop versions return turns without persisted items. Read only the
    # verified thread's own rollout, never summaries or tool output as user intent.
    path = Path(thread["path"]).resolve()
    if path.suffix != ".jsonl" or thread_id not in path.name:
        raise RuntimeError("官方返回的对话文件路径无法核对 threadId")
    with path.open(encoding="utf-8-sig") as stream:
        meta = json.loads(stream.readline())
        if meta.get("type") != "session_meta" or meta.get("payload", {}).get("id") != thread_id:
            raise RuntimeError("对话文件 threadId 不一致")
        for line in stream:
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                if not line.endswith("\n"):
                    break  # A currently running thread can have an incomplete final line.
                raise
            item = record.get("payload", {})
            if record.get("type") != "response_item" or item.get("type") != "message":
                continue
            role = item.get("role")
            if role != "user" and not (role == "assistant" and item.get("phase") == "final_answer"):
                continue
            text = "\n".join(part.get("text", "") for part in item.get("content", [])
                             if part.get("type") in ("input_text", "output_text", "text"))
            # Host-injected user envelopes are configuration context, not tasks.
            if role == "user":
                text = task_text(text)
            if text.strip():
                output.append({"role": role, "text": text})
    return output


def excerpt(history):
    users = [i for i, message in enumerate(history) if message["role"] == "user"]
    finals = [i for i, message in enumerate(history) if message["role"] == "assistant"]
    selected = set(users[:3] + users[-4:] + finals[-1:])
    result = []
    for i in sorted(selected):
        message = history[i]
        result.append({**message, "text": message["text"][:6000], "index": i,
                       "truncated": len(message["text"]) > 6000})
    return {"messages": result, "totalMessages": len(history),
            "hasMore": len(selected) < len(history) or any(m["truncated"] for m in result)}


def scan(args):
    now = datetime.now(SHANGHAI)
    start = now - timedelta(days=2)
    directory = Path(args.work_dir) / now.strftime("%Y%m%d-%H%M%S-%f")
    directory.mkdir(mode=0o700, parents=True)
    inventory = {"version": 2, "timeField": "updatedAt", "complete": False, "start": start.isoformat(), "end": now.isoformat(),
                 "currentThreadId": args.current_thread_id, "records": [], "failures": [],
                 "olderNotRequired": 0}
    rpc = None
    try:
        if not args.current_thread_id:
            raise RuntimeError("无法取得当前运行 threadId，请显式提供 --current-thread-id")
        executable = find_codex(args.codex)
        with tempfile.TemporaryDirectory() as temp:
            kinds = protocol(executable, Path(temp))
        rpc = RPC(executable)
        found = list_threads(rpc, start, kinds)
        # Recently updated sessions may have been created years ago.
        for thread_id, data in session_candidates(start).items():
            found.setdefault(thread_id, {}).update(data)
        found.setdefault(args.current_thread_id, {})
        for thread_id, data in found.items():
            original = data.get("listed", {}).get("name")
            try:
                listed = data.get("listed")
                if listed and hidden(listed, data.get("meta")):
                    continue
                if listed and updated(listed) < start:
                    inventory["olderNotRequired"] += 1
                    continue
                thread = rpc.read(thread_id)
                original = thread.get("name")
                if hidden(thread, data.get("meta")):
                    continue
                activity = updated(thread)
                if activity < start:
                    inventory["olderNotRequired"] += 1
                    continue
                if not start <= activity <= now:
                    continue
                stamp = created(thread)
                record = {"id": thread_id, "name": original, "date": stamp.strftime("%m%d"),
                          "state": stable_state(thread), "archived": data.get("archived"),
                          "updatedAt": thread.get("updatedAt"), "standard": is_standard(original)}
                if not record["standard"]:
                    record["history"] = history(rpc, thread_id)
                inventory["records"].append(record)
            except Exception as exc:
                inventory["failures"].append({"id": thread_id, "name": original, "reason": str(exc)})
        if any(failure.get("id") == args.current_thread_id for failure in inventory["failures"]):
            raise RuntimeError("当前运行线程无法可靠读取，停止写入")
        inventory["complete"] = True
    except Exception as exc:
        inventory["failures"].append({"name": "完整盘点", "reason": str(exc)})
    finally:
        if rpc:
            rpc.close()
    dump(directory / "inventory.json", inventory)
    candidates = [{"id": row["id"], "name": row["name"], "date": row["date"],
                   "current": row["id"] == args.current_thread_id, **excerpt(row["history"])}
                  for row in inventory["records"] if not row["standard"]]
    dump(directory / "candidates.json", candidates)
    print(json.dumps({"complete": inventory["complete"], "inventory": str(directory / "inventory.json"),
                      "candidates": str(directory / "candidates.json"), "candidateCount": len(candidates),
                      "standardCount": sum(row["standard"] for row in inventory["records"]),
                      "olderNotRequired": inventory["olderNotRequired"],
                      "failureCount": len(inventory["failures"])}, ensure_ascii=False))
    return 0 if inventory["complete"] else 1


def target_name(record, decision):
    if decision.get("type") not in TYPES:
        raise ValueError("类型不在允许列表")
    topic = decision.get("topic")
    if not isinstance(topic, str) or not topic.strip() or any(c in topic for c in "｜\r\n"):
        raise ValueError("主题无效")
    return record["date"] + "｜" + decision["type"] + "｜" + topic.strip()


def prepare(inventory, decisions):
    if not inventory.get("complete"):
        raise ValueError("完整盘点未成功，禁止写入")
    candidates = {row["id"]: row for row in inventory["records"] if not row["standard"]}
    selected = {}
    if not isinstance(decisions, list):
        raise ValueError("决策文件必须为 JSON 数组")
    for item in decisions:
        if not isinstance(item, dict) or item.get("id") not in candidates or item["id"] in selected:
            raise ValueError("决策包含未知或重复 threadId")
        selected[item["id"]] = None if item.get("unclear") is True else target_name(candidates[item["id"]], item)
    # Omitted candidates are conservatively retained, never guessed.
    return [(row, selected.get(row["id"])) for row in candidates.values()]


def rename_one(rpc, row, name, allow_active=False):
    before = rpc.read(row["id"])
    if is_standard(before.get("name")):
        return "standard"
    if before.get("name") != row["name"] or stable_state(before) != row["state"]:
        raise RuntimeError("盘点后名称或元数据已变化，保留当前状态")
    if not allow_active and before.get("updatedAt") != row.get("updatedAt"):
        raise RuntimeError("盘点后对话已活动，保留当前标题，下次重新判断")
    failure = None
    for attempt in range(2):
        try:
            rpc.call("thread/name/set", {"threadId": row["id"], "name": name})
            after = rpc.read(row["id"])
            if after.get("name") != name:
                raise RuntimeError("标题回读不一致")
            if stable_state(after) != row["state"]:
                raise RuntimeError("可见元数据发生变化")
            return "modified"
        except Exception as exc:
            failure = exc
            current = rpc.read(row["id"])
            # A lost response may already have committed the requested name.
            if current.get("name") == name and stable_state(current) == row["state"]:
                return "modified"
            if current.get("name") != row["name"] or stable_state(current) != row["state"]:
                break
            if attempt or any(word in str(exc).lower() for word in ("no rollout", "not found", "permission", "archived")):
                break
    raise RuntimeError(str(failure))


def apply(args):
    inventory = load(args.inventory)
    actions = prepare(inventory, load(args.decisions))
    if args.dry_run:
        print(json.dumps({"dryRun": True, "targets": [{"id": row["id"], "name": name} for row, name in actions],
                          "failureCount": len(inventory["failures"])}, ensure_ascii=False))
        return 0
    directory = Path(args.inventory).resolve().parent
    lock = directory / "apply.lock"
    descriptor = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    os.close(descriptor)
    failures = list(inventory["failures"])
    counts = {"modified": 0, "standard": sum(row["standard"] for row in inventory["records"]), "unclear": 0}
    verified = []
    processed = set()
    rpc = None
    try:
        rpc = RPC(find_codex(args.codex))
        for offset in range(0, len(actions), 20):
            for row, name in actions[offset:offset + 20]:
                processed.add(row["id"])
                if name is None:
                    counts["unclear"] += 1
                    continue
                try:
                    # The maintenance run naturally gains messages after its scan.
                    current_id = current_thread_id()
                    own_run = row["id"] == inventory.get("currentThreadId") == current_id
                    result = rename_one(rpc, row, name, allow_active=own_run)
                    counts[result] += 1
                    if result == "modified":
                        verified.append((row, name))
                except Exception as exc:
                    failures.append({"id": row["id"], "name": row["name"], "reason": str(exc)})
        for row, name in verified:
            try:
                final = rpc.read(row["id"])
                if final.get("name") != name or stable_state(final) != row["state"]:
                    raise RuntimeError("最终标题或可见元数据核验不一致")
            except Exception as exc:
                counts["modified"] -= 1
                failures.append({"id": row["id"], "name": row["name"], "reason": str(exc)})
    except Exception as exc:
        for row, name in actions:
            if row["id"] not in processed:
                if name is None:
                    counts["unclear"] += 1
                else:
                    failures.append({"id": row["id"], "name": row["name"], "reason": str(exc)})
        if not actions:
            failures.append({"name": "标题执行", "reason": str(exc)})
    finally:
        if rpc:
            rpc.close()
        lock.unlink()
    result = {"dates": [inventory["start"][:10], inventory["end"][:10]], **counts,
              "olderNotRequired": inventory.get("olderNotRequired", 0),
              "failed": len(failures), "failures": failures}
    dump(directory / "result.json", result)
    print(report(result))
    return 1 if failures else 0


def report(result):
    if result["modified"] == 0 and result["failed"] == 0:
        return "今日无需修改"
    line = "、".join(result["dates"]) + f"：已修改 {result['modified']}，已规范跳过 {result['standard']}，主题不明保留 {result['unclear']}，失败 {result['failed']}。"
    if result["failures"]:
        line += "\n" + "\n".join(f"{failure.get('name') or '（空名称）'}：{failure['reason']}" for failure in result["failures"])
    return line


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex", help="官方 codex.exe 路径；默认自动发现")
    commands = parser.add_subparsers(dest="command", required=True)
    scanning = commands.add_parser("scan", help="完整只读盘点，输出待命名对话")
    scanning.add_argument("--work-dir", default=str(DEFAULT_WORK))
    scanning.add_argument("--current-thread-id", default=current_thread_id())
    scanning.set_defaults(handler=scan)
    applying = commands.add_parser("apply", help="按 agent 决策修改标题并核验")
    applying.add_argument("--inventory", required=True)
    applying.add_argument("--decisions", required=True)
    applying.add_argument("--dry-run", action="store_true")
    applying.set_defaults(handler=apply)
    context = commands.add_parser("context", help="查看候选对话的完整用户消息及最终回答")
    context.add_argument("--inventory", required=True)
    context.add_argument("--id", required=True)
    def show_context(args):
        record = next(row for row in load(args.inventory)["records"] if row["id"] == args.id)
        print(json.dumps(record.get("history", []), ensure_ascii=False, indent=2))
        return 0
    context.set_defaults(handler=show_context)
    args = parser.parse_args()
    try:
        return args.handler(args)
    except Exception as exc:
        print(json.dumps({"failed": 1, "reason": str(exc)}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
