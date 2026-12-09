[CmdletBinding()]
param(
    [int]$L = 0,
    [int]$Threads = 0
)

$ErrorActionPreference = 'Stop'
$ProjectDir = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $ProjectDir

if (-not (Test-Path -LiteralPath 'IsingLoop.exe')) {
    throw 'No s''ha trobat IsingLoop.exe. Compileu IsingLoop.f90 abans d''executar aquest script.'
}

if (-not (Test-Path -LiteralPath 'IsingLoop.nml')) {
    throw 'No s''ha trobat IsingLoop.nml a la carpeta del projecte.'
}

New-Item -ItemType Directory -Force -Path 'resultsLoop' | Out-Null

$exe = Join-Path $ProjectDir 'IsingLoop.exe'
if ($Threads -gt 0) {
    $env:OMP_NUM_THREADS = [string]$Threads
}

Write-Host "Executant IsingLoop. Resultats a: $((Join-Path $ProjectDir 'resultsLoop'))"
if ($L -gt 0) {
    & $exe ([string]$L)
} else {
    & $exe
}
if ($LASTEXITCODE -ne 0) {
    throw "IsingLoop ha acabat amb el codi d'error $LASTEXITCODE."
}
