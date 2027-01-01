<#
.SYNOPSIS
Installs router/ROUTER.md into the global instruction file of every agent found on this machine,
and copies each folder in skills/ into the shared skill folders.

.EXAMPLE
powershell -ExecutionPolicy Bypass -File .\sync.ps1          # install or update
powershell -ExecutionPolicy Bypass -File .\sync.ps1 -Check   # report only, change nothing
pwsh ./sync.ps1                                              # macOS or Linux
#>
[CmdletBinding()]
param(
    [switch]$Check,
    [string]$HomeDir = [Environment]::GetFolderPath('UserProfile')
)

$ErrorActionPreference = 'Stop'
$Begin = '<!-- skill-developer:router:begin -->'
$End = '<!-- skill-developer:router:end -->'
$Utf8 = New-Object System.Text.UTF8Encoding($false)

$router = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'router/ROUTER.md'), $Utf8).Replace("`r`n", "`n").Trim()
$block = "$Begin`n$router`n$End"

# Each agent's folder in the home directory, and its global instruction file
$targets = @(
    @{ Agent = 'Claude Code'; Dir = '.claude'; File = 'CLAUDE.md' },
    @{ Agent = 'Codex'; Dir = '.codex'; File = 'AGENTS.md' },
    @{ Agent = 'Gemini CLI'; Dir = '.gemini'; File = 'GEMINI.md' },
    @{ Agent = 'OpenCode'; Dir = '.config/opencode'; File = 'AGENTS.md' },
    @{ Agent = 'Copilot CLI'; Dir = '.copilot'; File = 'copilot-instructions.md' }
)

$backupDir = Join-Path $HomeDir (".agents/backup/" + (Get-Date -Format 'yyyyMMdd-HHmmss'))
$stale = 0

foreach ($t in $targets) {
    $dir = Join-Path $HomeDir $t.Dir
    $path = Join-Path $dir $t.File
    if (-not (Test-Path $dir)) { Write-Host "skip      $($t.Agent): $dir not found"; continue }

    $old = ''
    if (Test-Path $path) { $old = [IO.File]::ReadAllText($path, $Utf8).Replace("`r`n", "`n") }

    $i = $old.IndexOf($Begin)
    $j = $old.IndexOf($End)
    if ($i -ge 0 -and $j -gt $i) {
        $new = $old.Substring(0, $i) + $block + $old.Substring($j + $End.Length)
    } elseif ($i -ge 0 -or $j -ge 0) {
        throw "$path has a broken router block. Fix its markers by hand, then run again."
    } elseif ($old.Trim().Length -eq 0) {
        $new = "$block`n"
    } else {
        # Keep what the file already holds, such as another tool's block
        $new = $old.TrimEnd() + "`n`n$block`n"
    }

    if ($new -eq $old) { Write-Host "ok        $($t.Agent): $path"; continue }
    if ($Check) { Write-Host "outdated  $($t.Agent): $path"; $stale++; continue }

    if ((Test-Path $path) -and $old.Trim().Length -gt 0) {
        New-Item -ItemType Directory -Force $backupDir | Out-Null
        Copy-Item $path (Join-Path $backupDir ($t.Dir.Replace('/', '_').TrimStart('.') + '-' + $t.File))
    }
    [IO.File]::WriteAllText($path, $new, $Utf8)
    Write-Host "updated   $($t.Agent): $path"
}

# Skills: each folder in skills/ is copied whole into every shared skill folder.
# Codex, Cursor, Gemini CLI, Copilot CLI, and OpenCode read ~/.agents/skills; Claude Code reads ~/.claude/skills.
$skillRoots = @(
    @{ Parent = '.agents'; Dir = '.agents/skills' },
    @{ Parent = '.claude'; Dir = '.claude/skills' }
)
$Marker = '.skill-developer'

function Get-Tree([string]$dir) {
    $full = (Resolve-Path -LiteralPath $dir).Path
    $map = @{}
    Get-ChildItem -LiteralPath $full -Recurse -File -Force | ForEach-Object {
        $rel = $_.FullName.Substring($full.Length).TrimStart('\', '/').Replace('\', '/')
        if ($rel -ne $Marker) { $map[$rel] = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash }
    }
    $map
}

function Test-SameTree($a, $b) {
    if ($a.Count -ne $b.Count) { return $false }
    foreach ($k in $a.Keys) { if ($b[$k] -ne $a[$k]) { return $false } }
    $true
}

$skillsSrc = Join-Path $PSScriptRoot 'skills'
$skills = @()
if (Test-Path $skillsSrc) { $skills = @(Get-ChildItem -LiteralPath $skillsSrc -Directory) }

foreach ($r in $skillRoots) {
    if (-not (Test-Path (Join-Path $HomeDir $r.Parent))) { Write-Host "skip      skills: $(Join-Path $HomeDir $r.Parent) not found"; continue }
    $root = Join-Path $HomeDir $r.Dir
    foreach ($s in $skills) {
        $dest = Join-Path $root $s.Name
        $exists = Test-Path $dest
        # Never overwrite a skill of the same name that this repo did not install
        if ($exists -and -not (Test-Path (Join-Path $dest $Marker))) {
            throw "$dest exists but was not installed by sync.ps1. Rename or move it, then run again."
        }
        if ($exists -and (Test-SameTree (Get-Tree $s.FullName) (Get-Tree $dest))) { Write-Host "ok        skill $($s.Name): $dest"; continue }
        if ($Check) { Write-Host "outdated  skill $($s.Name): $dest"; $stale++; continue }

        if ($exists) {
            New-Item -ItemType Directory -Force $backupDir | Out-Null
            Copy-Item -LiteralPath $dest -Destination (Join-Path $backupDir ('skills-' + $r.Parent.TrimStart('.') + '-' + $s.Name)) -Recurse
            Remove-Item -LiteralPath $dest -Recurse -Force -Confirm:$false
        }
        New-Item -ItemType Directory -Force $root | Out-Null
        Copy-Item -LiteralPath $s.FullName -Destination $dest -Recurse
        [IO.File]::WriteAllText((Join-Path $dest $Marker), "Installed by sync.ps1 from Skill-Developer. Edit the repo, not this copy.`n", $Utf8)
        Write-Host "updated   skill $($s.Name): $dest"
    }
}

if ($Check -and $stale -gt 0) { exit 1 }
