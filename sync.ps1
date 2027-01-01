<#
.SYNOPSIS
Installs router/ROUTER.md into the global instruction file of every agent found on this machine.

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

if ($Check -and $stale -gt 0) { exit 1 }
