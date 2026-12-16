[CmdletBinding()]
param(
    [ValidateSet('Console','Tests','Editor','Inventory','Development','Shipping')]
    [string]$Target='Tests',
    [string]$Bulk=$env:QIN_BULK,
    [string]$Engine=$env:QIN_ENGINE,
    [ValidatePattern('^[A-Za-z0-9_-]{1,48}$')]
    [string]$Name=('Run_'+(Get-Date -Format yyyyMMdd_HHmmss_fff))
)
# Each invocation writes to a fresh destination. No staging inside the live release.
$ErrorActionPreference='Stop'
# In Windows PowerShell 5.1 -File, PSScriptRoot may be empty during parameter binding.
if (!$Bulk) { $Bulk=Join-Path $PSScriptRoot '..\..\Out' }
if ($Target -notin @('Console','Tests')) {
    if (!$Engine) {
        foreach ($candidate in @("$env:ProgramFiles\Epic Games\UE_5.9\Engine","$HOME\Epic Games\UE_5.9\Engine")) {
            if (Test-Path -LiteralPath "$candidate\Build\BatchFiles\Build.bat" -PathType Leaf) {
                $Engine=$candidate
                break
            }
        }
    }
    if (!$Engine -or !(Test-Path -LiteralPath "$Engine\Build\BatchFiles\Build.bat" -PathType Leaf)) {
        throw 'UE 5.9 not found. Set -Engine or QIN_ENGINE to the Engine folder containing Build and Binaries.'
    }
    $Engine=(Get-Item -LiteralPath $Engine).FullName
}
$Project=(Get-Item -LiteralPath (Join-Path $PSScriptRoot '..\QinArray.uproject')).FullName
$Root=Split-Path -Parent $Project
$Bulk=$ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Bulk)
$dest=Join-Path $Bulk "Build\$Name"
if(Test-Path -LiteralPath $dest){throw "Choose a new -Name. Directory already exists: $dest"}
$env:QIN_BULK=$Bulk
$env:PYTHONUTF8='1'
$env:PYTHONDONTWRITEBYTECODE='1'
$null=New-Item -ItemType Directory -Path $dest
$null=New-Item -ItemType Directory -Path (Join-Path $Bulk 'Work\Measurements') -Force
Write-Output "Destination $dest"
function Confirm-TianShuExit([string]$step) {
    if($LASTEXITCODE -ne 0){throw "$step failed with exit code $LASTEXITCODE"}
}
function Build-TianShuConsole([string]$source,[string]$file) {
    & cl.exe /nologo /std:c++20 /EHsc /utf-8 /O2 /W4 /MT /I Source/QinArray "/Fo$dest\$file.obj" "/Fe$dest\$file.exe" $source
    Confirm-TianShuExit $file
}
Push-Location -LiteralPath $Root
try {
    if($Target -in @('Console','Tests')){
        if(-not (Get-Command 'cl.exe' -ErrorAction SilentlyContinue)){
            $finder=Join-Path ([Environment]::GetFolderPath('ProgramFilesX86')) 'Microsoft Visual Studio\Installer\vswhere.exe'
            $dev="$env:ProgramFiles\Microsoft Visual Studio\2022\Community\Common7\Tools\Launch-VsDevShell.ps1"
            if(Test-Path -LiteralPath $finder){
                $vs=(& $finder -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath)
                if($vs){$dev=Join-Path $vs 'Common7\Tools\Launch-VsDevShell.ps1'}
            }
            if(-not (Test-Path -LiteralPath $dev)){throw 'Use a Visual Studio x64 Developer PowerShell with MSVC installed.'}
            & $dev -Arch amd64 -HostArch amd64 -SkipAutomaticLocation | Out-Null
        }
        Build-TianShuConsole 'Pipeline\CLI\ts.cpp' 'TianShuCLI'
        & "$dest\TianShuCLI.exe" calc add 13 29
        Confirm-TianShuExit 'smoke test'
        if($Target -eq 'Tests'){
            foreach($nameOfTest in 'verify','map','experiment','dispatch','survey','orbits','banner','hands','edict'){
                Build-TianShuConsole "Tests\$nameOfTest.cpp" $nameOfTest
                $lines=(& "$dest\$nameOfTest.exe")
                Confirm-TianShuExit $nameOfTest
                $lines | Set-Content -LiteralPath "$dest\$nameOfTest.txt" -Encoding UTF8
                $lines
            }
            & python 'Pipeline\QA\cli.py' "$dest\TianShuCLI.exe" $dest
            Confirm-TianShuExit 'console interface'
        }
    }else{
        $bb=Join-Path $Engine 'Build\BatchFiles'
        & "$bb\Build.bat" QinArrayEditor Win64 Development "-Project=$Project" -WaitMutex -NoHotReloadFromIDE
        Confirm-TianShuExit 'QinArrayEditor'
        if($Target -eq 'Inventory'){
            & "$Engine\Binaries\Win64\UnrealEditor-Cmd.exe" $Project -run=pythonscript "-script=$Root\Pipeline\UE\inventory.py" -unattended -NoSplash -nosound -nop4 -NoLiveCoding -NoLoadingScreen -ModelContextProtocolPort=18541 -RenderOffscreen -AllowCommandletRendering -stdout -FullStdOutLogOutput "-abslog=$dest\inventory.log"
            Confirm-TianShuExit 'UE inventory'
        }
        if($Target -in @('Development','Shipping')){
            & "$bb\RunUAT.bat" BuildCookRun "-project=$Project" -nop4 -utf8output -nocompileeditor -platform=Win64 -targetplatform=Win64 "-clientconfig=$Target" -build -cook -map=/Game/Qin/Maps/L_Tianshu -stage -pak -iostore -compressed -nodebuginfo -archive "-stagingdirectory=$dest\Stage" "-archivedirectory=$dest\Package" -unattended -NoSign -NoLiveCoding
            Confirm-TianShuExit "UAT $Target"
            if(-not (Test-Path -LiteralPath "$dest\Package\Windows\QinArray.exe")){throw 'Missing bootstrap executable'}
            Write-Output "$dest\Package\Windows\QinArray.exe"
        }
    }
} finally {
    Pop-Location
}
Write-Output "OK $Target -> $dest"
