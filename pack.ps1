# Builds dist/<skill>.zip for apps that take skills as an upload (Claude Desktop, claude.ai, ChatGPT).
# Each zip holds one folder named after the skill, with SKILL.md inside it.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
$root = $PSScriptRoot
$dist = Join-Path $root 'dist'
New-Item -ItemType Directory -Force $dist | Out-Null

foreach ($skill in Get-ChildItem (Join-Path $root 'skills') -Directory) {
    if (-not (Test-Path (Join-Path $skill.FullName 'SKILL.md'))) { continue }
    $zip = Join-Path $dist "$($skill.Name).zip"
    if (Test-Path $zip) { Remove-Item $zip }
    # Copy first so caches never end up in the zip.
    $tmp = Join-Path ([IO.Path]::GetTempPath()) ("skill-pack-" + [guid]::NewGuid())
    $stage = Join-Path $tmp $skill.Name
    Copy-Item $skill.FullName $stage -Recurse
    Get-ChildItem $stage -Recurse -Force | Where-Object { $_.Name -in '__pycache__', '.skill-developer', '.DS_Store' -or $_.Extension -eq '.pyc' } | Remove-Item -Recurse -Force
    # Not Compress-Archive: on PowerShell 5.1 it writes "\" in entry names, which some uploaders reject.
    $archive = [IO.Compression.ZipFile]::Open($zip, 'Create')
    try {
        foreach ($file in Get-ChildItem $stage -Recurse -File -Force) {
            $entry = $skill.Name + '/' + $file.FullName.Substring($stage.Length + 1).Replace('\', '/')
            [IO.Compression.ZipFileExtensions]::CreateEntryFromFile($archive, $file.FullName, $entry) | Out-Null
        }
    } finally { $archive.Dispose() }
    Remove-Item $tmp -Recurse -Force
    Write-Output ("packed    {0}" -f $zip)
}

$short = Join-Path $root 'router\ROUTER-short.md'
$chars = (Get-Content $short -Raw).Length
Write-Output ("router    ROUTER-short.md has {0} characters" -f $chars)
