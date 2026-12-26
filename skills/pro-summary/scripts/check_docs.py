"""Read-only checks for common local Markdown links and explicit file counts."""

import argparse
import html
from pathlib import Path
import re
import sys
from urllib.parse import unquote


FENCE = re.compile(r" {0,3}(`{3,}|~{3,})")
INLINE_CODE = re.compile(r"(`+).*?\1(?!`)")
DEST = r'<([^<>]+)>|((?:\\.|[^\\()\s]|\([^()\s]*\))+)'
TITLE = r"""(?:\s+(?:"[^"]*"|'[^']*'|\([^()]*\)))?"""
LINK = re.compile(r"(?<!\\)\]\(\s*(?:" + DEST + ")" + TITLE + r"\s*\)")
DEFINITION = re.compile(r"^ {0,3}\[[^\]]+\]:\s*(?:" + DEST + ")" + TITLE + r"\s*$")


def prose(path):
    """Keep line numbers and ignore examples in code and HTML comments."""
    fence = None
    in_comment = False
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if fence:
            if fence.fullmatch(line):
                fence = None
            continue
        if not in_comment and (match := FENCE.match(line)):
            marker = match[1]
            fence = re.compile(r" {0,3}" + marker + marker[0] + r"*\s*")
            continue
        if not in_comment and line.startswith(("    ", "\t")):
            continue
        visible = ""
        while line:
            if in_comment:
                _, end, line = line.partition("-->")
                in_comment = not end
            else:
                text, start, line = line.partition("<!--")
                visible += text
                in_comment = bool(start)
        if visible:
            yield number, visible


def links(line):
    line = INLINE_CODE.sub("", line)
    for pattern in (LINK, DEFINITION):
        for match in pattern.finditer(line):
            raw = match[1] or match[2]
            # Strip parameters before decoding, so a literal %23 in a name survives.
            target = re.split(r"[?#]", html.unescape(raw), maxsplit=1)[0]
            target = unquote(re.sub(r"\\([()])", r"\1", target))
            if not target or re.match(r"^(?:[/\\]|[a-zA-Z][\w+.-]*:)", target):
                continue
            yield target


def check_links(root, name, lines):
    checked = skipped = missing = 0
    for number, line in lines:
        for target in links(line):
            path = (root / name).parent.joinpath(target).resolve()
            if not path.is_relative_to(root):
                skipped += 1
                continue
            checked += 1
            if not path.exists():
                print(f"{name}:{number}: missing {target}")
                missing += 1
    print(f"{name}: {checked} local links, {missing} missing, {skipped} outside root")
    return missing


def check_count(root, name, lines, phrase, pattern):
    if phrase.count("{n}") != 1 or phrase.strip() == "{n}":
        raise ValueError("count phrase needs context and one {n}")
    if not pattern or Path(pattern).anchor or ".." in Path(pattern).parts:
        raise ValueError("use a relative file glob under the project root")
    prefix, suffix = phrase.split("{n}")
    claim = re.compile(re.escape(prefix) + r"(?<!\d)(?<!\d[.,])([0-9]+)(?![.,]?\d)" + re.escape(suffix))
    found = [(n, int(m[1])) for n, line in lines for m in claim.finditer(line)]
    if len(found) != 1:
        raise ValueError(f"{name}: expected one count for {phrase!r}, found {len(found)}")
    number, stated = found[0]
    actual = sum(1 for f in root.glob(pattern) if f.resolve().is_relative_to(root) and f.is_file())
    print(f"{name}:{number}: stated {stated}, found {actual} files matching {pattern}")
    return stated != actual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("docs", nargs="*", help="Markdown files to check for links")
    parser.add_argument("--count", nargs=3, action="append", default=[],
                        metavar=("DOC", "PHRASE", "GLOB"), help="compare a literal phrase containing {n} to a file glob")
    args = parser.parse_args()
    if not args.docs and not args.count:
        parser.error("provide documents or --count")
    try:
        root = args.root.resolve(strict=True)
        files = {}
        for name in dict.fromkeys(args.docs + [item[0] for item in args.count]):
            path = (root / name).resolve()
            if not path.is_relative_to(root) or path.suffix.lower() not in (".md", ".markdown"):
                raise ValueError(f"expected a Markdown file in the project: {name}")
            files[name] = list(prose(path))
        failures = sum(check_links(root, name, files[name]) for name in dict.fromkeys(args.docs))
        for name, phrase, pattern in args.count:
            failures += check_count(root, name, files[name], phrase, pattern)
        return int(bool(failures))
    except (OSError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
