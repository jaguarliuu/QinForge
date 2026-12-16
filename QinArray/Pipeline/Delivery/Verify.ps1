# Portable integrity check for the shipped payload. Supports Windows PowerShell 5.1.
[CmdletBinding()]
param([string]$Root)
$ErrorActionPreference='Stop'
if (!$Root) { $Root=Join-Path $PSScriptRoot '..' }
$dir=(Get-Item -LiteralPath $Root).FullName.TrimEnd('\')+'\'
$manifest=Join-Path $dir 'Integrity.sha256'
$records=Get-Content -Encoding UTF8 -LiteralPath $manifest
$checked=0
$failed=0
$bytes=0L
$seen=@{}
foreach($line in $records) {
    if ($line -notmatch '^([0-9a-fA-F]{64})  ([^:]+)$'){throw 'Bad manifest record'}
    $expected=$Matches[1]
    $part=$Matches[2]
    $file=[IO.Path]::GetFullPath((Join-Path $dir $part))
    if ([IO.Path]::IsPathRooted($part) -or !$file.StartsWith($dir,[StringComparison]::OrdinalIgnoreCase) -or $seen.ContainsKey($file)){throw "Unsafe or duplicate record: $part"}
    $seen[$file]=$true
    $checked++
    if (!(Test-Path -LiteralPath $file -PathType Leaf)) {Write-Warning "Missing $part";$failed++;continue}
    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $expected) {Write-Warning "Mismatch $part";$failed++}
    $bytes+=(Get-Item -LiteralPath $file).Length
}
if ($failed -ne 0 -or $checked -eq 0){throw "$failed problems in $checked records"}
Write-Output "PASS SHA256 $checked files $bytes bytes"

