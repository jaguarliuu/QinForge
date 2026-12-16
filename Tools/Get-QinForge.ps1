# Windows PowerShell 5.1 / PowerShell 7. Only fetches assets pinned by this checkout.
[CmdletBinding()]
param(
    [ValidateSet('Game','Gallery','Studio','All')]
    [string]$Set = 'Game',
    [string]$Cache
)
$ErrorActionPreference = 'Stop'
$version = 'v1.2.0'
$repo = (Get-Item -LiteralPath (Join-Path $PSScriptRoot '..')).FullName
$runtime = Join-Path $repo "Runtime\$version"
$base = "https://github.com/jaguarliuu/QinForge/releases/download/$version"
if (!$Cache) { $Cache = Join-Path $repo "Out\Packages\$version" }
$Cache = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Cache)
$null = [IO.Directory]::CreateDirectory($Cache)
Add-Type -AssemblyName System.IO.Compression.FileSystem
$packages = @()
if ($Set -ne 'Studio') { $packages += 'QinForge-Windows-x64.zip' }
if ($Set -in 'Gallery','All') {
    $packages += 'QinForge-Gallery.zip','QinForge-Film-4K-A.zip','QinForge-Film-4K-B.zip'
}
if ($Set -in 'Studio','All') { $packages += 'TianShu_Art.zip','QinForge-Studio.zip' }
$hashes = @{}
foreach ($line in Get-Content -Encoding UTF8 -LiteralPath "$PSScriptRoot\Release.sha256") {
    if ($line -notmatch '^([a-f0-9]{64})  ([a-z0-9_.-]+)$') { throw 'Invalid archive manifest' }
    $hashes[$Matches[2]] = $Matches[1]
}
function Assert-QinDigest([string]$Path, [string]$Expected) {
    if (!$Expected -or (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash -ne $Expected) {
        throw "SHA256 mismatch. Keep your edits or move this file aside, then retry: $Path"
    }
}
function Get-QinArchive([string]$Name) {
    $zip = Join-Path $Cache $Name
    if (!(Test-Path -LiteralPath $zip)) {
        $partial = "$zip.part"
        Write-Host "Downloading $Name from $base"
        if (Get-Command curl.exe -ErrorAction SilentlyContinue) {
            & curl.exe --fail --location --proto '=https' --proto-redir '=https' --retry 3 --connect-timeout 30 --continue-at - --output $partial "$base/$Name"
            if ($LASTEXITCODE -ne 0) { throw "curl failed. Retry to resume. For a manual download, place $Name in $Cache" }
        } else {
            [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
            Invoke-WebRequest -UseBasicParsing -Uri "$base/$Name" -OutFile $partial
        }
        Assert-QinDigest $partial $hashes[$Name]
        [IO.File]::Move($partial, $zip)
    } else {
        Assert-QinDigest $zip $hashes[$Name]
    }
    return $zip
}
$manifest = Get-Content -Encoding UTF8 -LiteralPath "$PSScriptRoot\Files.sha256"
foreach ($name in $packages) {
    $root = $runtime
    if ($name -in 'TianShu_Art.zip','QinForge-Studio.zip') { $root = $repo }
    $folder = [IO.Path]::GetFullPath($root).TrimEnd('\')+'\'
    $needed = @{}
    $count = 0
    foreach ($row in $manifest) {
        $group,$hash,$relative = $row -split '\|',3
        if ($group -ne $name) { continue }
        $target = [IO.Path]::GetFullPath((Join-Path $folder $relative))
        if (!$target.StartsWith($folder,[StringComparison]::OrdinalIgnoreCase) -or $relative.Contains(':')) {
            throw "Unsafe path: $relative"
        }
        $count++
        if (Test-Path -LiteralPath $target) {
            Assert-QinDigest $target $hash
        } else {
            $needed.Add($relative, @($target,$hash))
        }
    }
    if (!$count) { throw "Missing manifest for $name" }
    if ($needed.Count) {
        $file = Get-QinArchive $name
        $archive = [IO.Compression.ZipFile]::OpenRead($file)
        try {
            foreach ($key in $needed.Keys) {
                $target,$hash = $needed[$key]
                $entry = $archive.GetEntry($key)
                if (!$entry) { throw "Missing entry: $key" }
                $null = [IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($target))
                $temp = "$target." + [Guid]::NewGuid().ToString('N') + '.part'
                [IO.Compression.ZipFileExtensions]::ExtractToFile($entry,$temp,$false)
                Assert-QinDigest $temp $hash
                [IO.File]::Move($temp,$target)
            }
        } finally { $archive.Dispose() }
    }
    Write-Host "OK $name ($count files)"
}
if ($Set -ne 'Studio') { Write-Host "Player: $runtime\QinForge\Play.cmd" }
if ($Set -in 'Gallery','All') { Write-Host "Theater: $runtime\QinForge\index.html" }
if ($Set -in 'Studio','All') { Write-Host "Blender: $repo\Art\Blender\TS_Court.blend" }
