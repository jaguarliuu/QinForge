[CmdletBinding(DefaultParameterSetName='Calc')]
param(
    [Parameter(ParameterSetName='File',Mandatory=$true)][string]$Tape,
    [Parameter(ParameterSetName='Calc')][ValidateSet('add','sub','xor','and','or','nand','not','shl','shr')]
    [string]$Op='add',
    [Parameter(ParameterSetName='Calc')][ValidateRange(0,255)][int]$A=13,
    [Parameter(ParameterSetName='Calc')][ValidateRange(0,255)][int]$B=29,
    [string]$Blender="$env:ProgramFiles\Blender Foundation\Blender 5.2\blender.exe",
    [string]$Folder='',
    [string]$Master
)
# The full read-after-save test runs in a separate process with the master closed.
$ErrorActionPreference='Stop'
if (!$Master) { $Master=Join-Path $PSScriptRoot '..\Blender\TS_Court.blend' }
$cli=(Get-Item -LiteralPath "$PSScriptRoot\TianShuCLI.exe").FullName
$scriptFile=(Get-Item -LiteralPath "$PSScriptRoot\retape.py").FullName
$masterFile=(Get-Item -LiteralPath $Master).FullName
if(-not (Test-Path -LiteralPath $Blender -PathType Leaf)){
    $Blender=(Get-Command $Blender -CommandType Application -ErrorAction Stop).Source
}
if($PSCmdlet.ParameterSetName -eq 'File'){
    $inputFile=Get-Item -LiteralPath $Tape
    if($inputFile.Extension -ne '.qtf' -or $inputFile.Length -ne 8400180){throw 'Expected a QTF1 recording'}
    $bytes=[IO.File]::ReadAllBytes($inputFile.FullName)
    if([BitConverter]::ToUInt32($bytes,0) -ne 0x31465451){throw 'Invalid QTF1 header'}
    $codes=@{4='add';6='sub';8='and';10='or';12='xor';14='nand';16='not';17='shl';18='shr'}
    $opCode=[BitConverter]::ToInt32($bytes,24)
    if(-not $codes.ContainsKey($opCode)){throw 'Unsupported operation'}
    $Op=$codes[$opCode]
    $A=[BitConverter]::ToInt32($bytes,28)
    $B=[BitConverter]::ToInt32($bytes,32)
    if($A -lt 0 -or $A -gt 255 -or $B -lt 0 -or $B -gt 255){throw 'Invalid operands'}
}else{
    $Op=$Op.ToLowerInvariant()
    if($Op -in @('not','shl','shr')){$B=0}
}
if(-not $Folder){$Folder=Join-Path $PSScriptRoot '..\User\Reels'}
$stamp=Get-Date -Format 'yyyyMMdd_HHmmss_fff'
$base="TS_$($Op)_$($A)_$($B)"
$dest=[IO.Path]::GetFullPath((Join-Path $Folder "$($base)_$stamp"))
if(Test-Path -LiteralPath $dest){throw 'Directory already exists'}
$null=New-Item -ItemType Directory -Path $dest
$targetTape=Join-Path $dest "$base.qtf"
$scene=Join-Path $dest "$base.blend"
& $cli blender $targetTape $Op $A $B
if($LASTEXITCODE -ne 0){throw 'Calculation failed'}
if($PSCmdlet.ParameterSetName -eq 'File'){
    $original=(Get-FileHash -LiteralPath $inputFile.FullName -Algorithm SHA256).Hash
    $rebuilt=(Get-FileHash -LiteralPath $targetTape -Algorithm SHA256).Hash
    if($rebuilt -ne $original){throw 'The supplied QTF1 disagrees with the 30M flag CPU. Blender was not opened.'}
    Write-Output "Full CPU replay agrees with the original. SHA256 $original"
}
$opts=@('-b','--factory-startup','--disable-autoexec','--python-exit-code','1','--python',$scriptFile,'--')
& $Blender @opts $masterFile $targetTape $scene
if($LASTEXITCODE -ne 0){throw 'Rebinding failed'}
& $Blender @opts $scene $targetTape
if($LASTEXITCODE -ne 0){throw 'Read-after-save verification failed'}
Write-Output "Verified $scene"
