<#
.SYNOPSIS
    把仓库 skills/ 下的全部 skill 安装到目标 agent 的 skill 目录。

.PARAMETER Target
    目标 skill 目录。省略时依次回落到 $env:CODEX_HOME\skills、$HOME\.codex\skills。

.PARAMETER DryRun
    只打印将要执行的复制与删除，不写盘。

.PARAMETER Clean
    复制前依据目标目录中的 .agent-kit-manifest，只删除曾由本仓库安装、现已从 skills/ 移除的目录。
    不会误删独立仓库安装的 pro-* skill（如 pro-memory、pro-image-gen 等）。
#>
param(
    [string]$Target,
    [switch]$DryRun,
    [switch]$Clean
)

$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Resolve-Path (Join-Path $ScriptDir "..")
$SourceDir = Join-Path $RepoRoot "skills"

if (-not $Target) {
    if ($env:CODEX_HOME) {
        $Target = Join-Path $env:CODEX_HOME "skills"
    } else {
        $Target = Join-Path $HOME ".codex\skills"
    }
}

$Prefix = ""
if ($DryRun) { $Prefix = "[dry-run] " }

if (-not $DryRun) {
    New-Item -ItemType Directory -Force -Path $Target | Out-Null
}

$SourceNames = Get-ChildItem -Path $SourceDir -Directory | ForEach-Object { $_.Name }
$ManifestPath = Join-Path $Target ".agent-kit-manifest"

# --Clean：只删除 .agent-kit-manifest 中记录过、且已从本仓库移除的 skill，避免误删独立仓安装的 pro-* skill。
if ($Clean) {
    if ([string]::IsNullOrWhiteSpace($Target)) {
        Write-Error "目标目录为空，拒绝执行清理。"
        exit 1
    }
    if (Test-Path -Path $ManifestPath -PathType Leaf) {
        Get-Content -Path $ManifestPath | ForEach-Object {
            $Name = $_.Trim()
            if (-not [string]::IsNullOrWhiteSpace($Name) -and ($SourceNames -notcontains $Name)) {
                $OldPath = Join-Path $Target $Name
                if (Test-Path -Path $OldPath -PathType Container) {
                    Write-Host ("{0}remove {1} <- {2}" -f $Prefix, $Name, $OldPath)
                    if (-not $DryRun) {
                        Remove-Item -Path $OldPath -Recurse -Force
                    }
                }
            }
        }
    } else {
        Write-Host ("{0}skip clean: 未找到 {1}，为防止误删独立安装的 pro-* skill 跳过本次清理；安装后将生成清单。" -f $Prefix, $ManifestPath)
    }
}

Get-ChildItem -Path $SourceDir -Directory | ForEach-Object {
    $Destination = Join-Path $Target $_.Name

    # 先删除同名目录再复制，保证已从仓库删除的单个文件不残留。
    if (-not $DryRun) {
        if (-not [string]::IsNullOrWhiteSpace($Destination) -and (Test-Path -Path $Destination -PathType Container)) {
            Remove-Item -Path $Destination -Recurse -Force
        }
        Copy-Item -Path $_.FullName -Destination $Target -Recurse -Force
    }
    Write-Host ("{0}install {1} -> {2}" -f $Prefix, $_.Name, $Destination)
    if ($_.Name -eq "pro-stack") {
        Write-Host ("{0}pro-stack 使用随附的作者技术偏好（入口 references/preferences.md，按路线索引逐级进入各路线文件）。你是否有自己的偏好？如需自定义，请单独修改对应文件；选型流程直接使用文件内容。" -f $Prefix)
    }
}

if (-not $DryRun) {
    ($SourceNames | Sort-Object) -join "`n" | Set-Content -Path $ManifestPath -Encoding UTF8
}

Write-Host ""
Write-Host ("{0}[外部配套提醒] 以上仅安装本仓库自研 skills/，下列推荐外部能力未随脚本自动安装（如由 AI 代装，完成后请向用户汇报并询问是否补齐）：" -f $Prefix)
Write-Host ("{0}  - pro-memory CLI:      https://github.com/Zker67/pro-memory （独立开源跨 Agent 长期记忆系统，替代旧 .ai_memory/ 协议）" -f $Prefix)
Write-Host ("{0}  - context7 MCP:        https://github.com/upstash/context7" -f $Prefix)
Write-Host ("{0}  - fast-context MCP:    https://github.com/SammySnake-d/fast-context-mcp" -f $Prefix)
Write-Host ("{0}  - smart-search CLI:    https://github.com/konbakuyomu/smartsearch" -f $Prefix)
Write-Host ("{0}  - modern-web-guidance: https://github.com/GoogleChrome/modern-web-guidance （前端/Web 外部 Skill，需 Node 22+）" -f $Prefix)
Write-Host ("{0}  - cua-driver CLI:      https://github.com/trycua/cua （桌面 GUI 驱动，配合 pro-computer，推荐纯 CLI + Skill）" -f $Prefix)
Write-Host ("{0}  详情与安装方式见 README.md#外部工具。" -f $Prefix)
