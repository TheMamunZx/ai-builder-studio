[CmdletBinding()]
param(
    [string]$Target = "agents",
    [switch]$DryRun,
    [switch]$Help
)

$ErrorActionPreference = "Stop"

$SkillName = "ai-builder-studio"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$AgentsSrc = Join-Path $ScriptDir ".agents\skills\$SkillName"
$ClaudeSrc = Join-Path $ScriptDir ".claude\skills\$SkillName"
$HomeDir = if ($HOME) { $HOME } else { $env:USERPROFILE }

function Show-Usage {
    @"
Usage: .\install-global-windows.ps1 [-Target <name>] [-DryRun] [-Help]

Install the $SkillName master skill globally for AI coding agents.

Targets:
  agents       Universal Agent Skills path (~/.agents/skills/$SkillName) [default]
               Used by Codex, Gemini CLI, OpenCode, Cursor, VS Code Copilot
  claude       Claude Code (~/.claude/skills/$SkillName)
  antigravity  Google Antigravity (~/.gemini/antigravity/skills/$SkillName)
  codex        OpenAI Codex (~/.codex/skills/$SkillName)
  cursor       Cursor (~/.cursor/skills/$SkillName)
  vscode       VS Code GitHub Copilot (~/.copilot/skills/$SkillName)
  opencode     OpenCode (~/.config/opencode/skills/$SkillName)
  windsurf     Windsurf (~/.codeium/windsurf/skills/$SkillName)
  all          Install to all targets listed above

Options:
  -Target <name>  Target agent name (default: agents)
  -DryRun         Print actions without modifying the filesystem
  -Help           Show this help message and exit
"@
}

if ($Help) {
    Show-Usage
    exit 0
}

$TargetMap = [ordered]@{
    agents      = Join-Path $HomeDir ".agents\skills\$SkillName"
    claude      = Join-Path $HomeDir ".claude\skills\$SkillName"
    antigravity = Join-Path $HomeDir ".gemini\antigravity\skills\$SkillName"
    codex       = Join-Path $HomeDir ".codex\skills\$SkillName"
    cursor      = Join-Path $HomeDir ".cursor\skills\$SkillName"
    vscode      = Join-Path $HomeDir ".copilot\skills\$SkillName"
    opencode    = Join-Path $HomeDir ".config\opencode\skills\$SkillName"
    windsurf    = Join-Path $HomeDir ".codeium\windsurf\skills\$SkillName"
}

$NormalizedTarget = $Target.ToLowerInvariant()
if ($NormalizedTarget -eq "all") {
    $Selected = @($TargetMap.Keys)
} elseif ($TargetMap.Contains($NormalizedTarget)) {
    $Selected = @($NormalizedTarget)
} else {
    Write-Error "Unknown target '$Target'. Run with -Help to list valid targets."
    exit 1
}

foreach ($Name in $Selected) {
    $Src = if ($Name -eq "claude") { $ClaudeSrc } else { $AgentsSrc }
    $Dest = $TargetMap[$Name]

    if (-not (Test-Path -Path $Src -PathType Container)) {
        Write-Error "Source directory not found: $Src"
        exit 1
    }

    if ($DryRun) {
        Write-Host "[dry-run] ${Name}: replace $Dest with $Src"
        continue
    }

    $Parent = Split-Path -Parent $Dest
    if (-not (Test-Path -Path $Parent)) {
        New-Item -ItemType Directory -Force -Path $Parent | Out-Null
    }
    if (Test-Path -Path $Dest) {
        Remove-Item -Recurse -Force -Path $Dest
    }
    Copy-Item -Recurse -Force -Path $Src -Destination $Dest
    Write-Host "Installed [$Name]: $Src -> $Dest"
}
