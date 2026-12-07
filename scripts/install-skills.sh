#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
用法: install-skills.sh [选项] [目标目录]

选项:
  --dry-run   只打印将要执行的复制与删除，不写盘。
  --clean     复制前依据目标目录中的 .agent-kit-manifest，只删除曾由本仓库安装、
              现已从 skills/ 移除的目录，不会误删独立仓库安装的 pro-* skill。
  -h, --help  显示本帮助。

目标目录省略时依次回落到 $CODEX_HOME/skills、$HOME/.codex/skills。
USAGE
}

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "$script_dir/.." && pwd)"
source_dir="$repo_root/skills"

dry_run=0
clean=0
target_dir=""

# 参数顺序无关：选项与位置参数可任意穿插。
while [ "$#" -gt 0 ]; do
  case "$1" in
    --dry-run) dry_run=1 ;;
    --clean)   clean=1 ;;
    -h|--help) usage; exit 0 ;;
    --) shift; [ "$#" -gt 0 ] && target_dir="$1" ;;
    -*) printf '未知选项: %s\n\n' "$1" >&2; usage >&2; exit 2 ;;
    *)
      if [ -n "$target_dir" ]; then
        printf '只接受一个目标目录，已收到第二个: %s\n' "$1" >&2
        exit 2
      fi
      target_dir="$1"
      ;;
  esac
  shift
done

if [ -z "$target_dir" ]; then
  if [ -n "${CODEX_HOME:-}" ]; then
    target_dir="$CODEX_HOME/skills"
  else
    target_dir="$HOME/.codex/skills"
  fi
fi

prefix=""
[ "$dry_run" -eq 1 ] && prefix="[dry-run] "

if [ "$dry_run" -eq 0 ]; then
  mkdir -p "$target_dir"
fi

manifest_path="$target_dir/.agent-kit-manifest"

# --clean：只删除 .agent-kit-manifest 中记录过、且已从本仓库移除的 skill，避免误删独立仓安装的 pro-* skill。
if [ "$clean" -eq 1 ]; then
  if [ -z "$target_dir" ]; then
    printf '目标目录为空，拒绝执行清理。\n' >&2
    exit 1
  fi
  if [ -f "$manifest_path" ]; then
    while IFS= read -r name; do
      name="$(printf '%s' "$name" | tr -d '\r')"
      [ -z "$name" ] && continue
      if [ ! -d "$source_dir/$name" ] && [ -d "$target_dir/$name" ]; then
        printf '%sremove %s <- %s\n' "$prefix" "$name" "$target_dir/$name"
        [ "$dry_run" -eq 0 ] && rm -rf "$target_dir/$name"
      fi
    done < "$manifest_path"
  else
    printf '%sskip clean: 未找到 %s，为防止误删独立安装的 pro-* skill 跳过本次清理；安装后将生成清单。\n' "$prefix" "$manifest_path"
  fi
fi

installed_names=""
for skill_dir in "$source_dir"/*; do
  [ -d "$skill_dir" ] || continue
  skill_name="$(basename "$skill_dir")"
  destination="$target_dir/$skill_name"
  installed_names="${installed_names}${skill_name}
"

  # 先删除同名目录再复制，保证已从仓库删除的单个文件不残留。
  if [ "$dry_run" -eq 0 ]; then
    [ -n "$destination" ] && [ -d "$destination" ] && rm -rf "$destination"
    cp -R "$skill_dir" "$target_dir/"
  fi
  printf '%sinstall %s -> %s\n' "$prefix" "$skill_name" "$destination"
  if [ "$skill_name" = "pro-stack" ]; then
    printf '%spro-stack 使用随附的作者技术偏好（入口 references/preferences.md，按路线索引逐级进入各路线文件）。你是否有自己的偏好？如需自定义，请单独修改对应文件；选型流程直接使用文件内容。\n' "$prefix"
  fi
done

if [ "$dry_run" -eq 0 ]; then
  printf '%s' "$installed_names" | sed '/^$/d' | sort > "$manifest_path"
fi

printf '\n%s[外部配套提醒] 以上仅安装本仓库自研 skills/，下列推荐外部能力未随脚本自动安装（如由 AI 代装，完成后请向用户汇报并询问是否补齐）：\n' "$prefix"
printf '%s  - pro-memory CLI:      https://github.com/Zker67/pro-memory （独立开源跨 Agent 长期记忆系统，替代旧 .ai_memory/ 协议）\n' "$prefix"
printf '%s  - context7 MCP:        https://github.com/upstash/context7\n' "$prefix"
printf '%s  - fast-context MCP:    https://github.com/SammySnake-d/fast-context-mcp\n' "$prefix"
printf '%s  - smart-search CLI:    https://github.com/konbakuyomu/smartsearch\n' "$prefix"
printf '%s  - modern-web-guidance: https://github.com/GoogleChrome/modern-web-guidance （前端/Web 外部 Skill，需 Node 22+）\n' "$prefix"
printf '%s  - cua-driver CLI:      https://github.com/trycua/cua （桌面 GUI 驱动，配合 pro-computer，推荐纯 CLI + Skill）\n' "$prefix"
printf '%s  详情与安装方式见 README.md#外部工具。\n' "$prefix"
