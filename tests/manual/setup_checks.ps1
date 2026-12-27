# Isolate both storage and PATH. Run with powershell -NoProfile -File.
param([string]$FixtureZip)
$ErrorActionPreference = 'Stop'
$project = Split-Path (Split-Path $PSScriptRoot)
$script = Join-Path $project 'scripts\setup.ps1'
$previous = $env:LOCALAPPDATA
$oldPath = $env:Path
$sandbox = Join-Path ([IO.Path]::GetTempPath()) ("FormatForge test " + [guid]::NewGuid())
$env:LOCALAPPDATA = $sandbox
try {
    # Load the functions without invoking the command-line dispatch.
    $text = Get-Content -LiteralPath $script -Raw
    $end = $text.LastIndexOf("try {")
    if ($end -lt 0) { throw 'Setup entry point missing.' }
    . ([scriptblock]::Create($text.Substring(0,$end))) Install
    function ReadPath { return $script:fakePath }
    function WritePath($value) { $script:fakePath = $value }
    function Read-Host($prompt) { return 'y' }
    function Download($destination) {
        $script:downloads++
        if ($script:tamper) { Set-Content -LiteralPath $destination -Value 'bad' }
        else { Copy-Item -LiteralPath $FixtureZip -Destination $destination }
    }
    $script:fakePath = 'C:\Existing tools;D:\Other'
    $initial = $script:fakePath
    $script:downloads = 0
    $script:tamper = $true
    $env:Path = "$env:SystemRoot\System32;$env:SystemRoot\System32\WindowsPowerShell\v1.0"
    try {
        InstallTools
        throw 'Tampered archive accepted.'
    } catch {
        if ($_.Exception.Message -notlike '*checksum mismatch*') { throw }
    }
    if ((Test-Path $record) -or (Get-ChildItem $root) -or $script:fakePath -ne $initial) {
        throw 'Tampered install left state.'
    }
    Write-Host 'Tamper check passed.'
    if ($FixtureZip) {
        $script:tamper = $false
        InstallTools
        if ($script:fakePath -ne "$initial;$bin" -or !(WorkingPair $bin)) { throw 'Install failed.' }
        InstallTools
        if ($script:downloads -ne 2) { throw 'Duplicate download.' }
        $original = Get-Content -LiteralPath $record -Raw
        $invalid = $original | ConvertFrom-Json
        $invalid.folder = $sandbox
        $invalid | ConvertTo-Json | Set-Content -LiteralPath $record -Encoding UTF8
        try {
            UninstallTools
            throw 'Altered record accepted.'
        } catch {
            if ($_.Exception.Message -notlike '*Invalid installation record*') { throw }
        }
        if ($script:fakePath -ne "$initial;$bin" -or !(Test-Path $folder)) {
            throw 'Altered record changed installation.'
        }
        Set-Content -LiteralPath $record -Value $original -Encoding UTF8
        $script:fakePath += ';C:\Later'
        UninstallTools
        if ($script:fakePath -ne "$initial;C:\Later" -or (Test-Path $record) -or (Test-Path $folder)) {
            throw 'Uninstall failed.'
        }
        Write-Host 'Install, repeat and uninstall passed.'
    }
} finally {
    $env:LOCALAPPDATA = $previous
    $env:Path = $oldPath
    if (Test-Path -LiteralPath $sandbox) { Remove-Item -LiteralPath $sandbox -Recurse -Force }
}
