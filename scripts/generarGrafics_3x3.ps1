$ProjectDir = Split-Path -Parent $PSScriptRoot
$PlotScript = Join-Path $ProjectDir 'plotSeq_3x3.py'
$ResultsDir = Join-Path $ProjectDir 'resultsSeq'
$showSeed = $false

if (-not (Test-Path $PlotScript -PathType Leaf)) {
    throw "No s'ha trobat el script Python: $PlotScript"
}

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "No s'ha trobat Python al PATH. Activa l'entorn virtual abans d'executar aquest script."
}

$MapFiles = Get-ChildItem -LiteralPath $ResultsDir -Filter '*_map.conf' -File -ErrorAction SilentlyContinue
if (-not $MapFiles) {
    throw "No s'han trobat fitxers *_map.conf a $ResultsDir"
}

Push-Location $ProjectDir
try {
    Write-Host "Generant grafics 3x3 per $($MapFiles.Count) fitxer(s) .conf"
    if ($showSeed) {
        python $PlotScript
    }
    else {
        python $PlotScript --hide-seed
    }
    if ($LASTEXITCODE -ne 0) {
        throw "plotSeq_3x3.py ha fallat (exit code $LASTEXITCODE)."
    }
}
finally {
    Pop-Location
}
