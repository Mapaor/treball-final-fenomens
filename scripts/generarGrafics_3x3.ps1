$ProjectDir = Split-Path -Parent $PSScriptRoot
$PlotScript = Join-Path $ProjectDir 'plotSeq_3x3.py'
$ResultsDir = Join-Path $ProjectDir 'resultsSeq'
$LValues = @(8, 32, 128)
$Temperatures = @(0.8, 2.0, 2.2692, 3.0, 8.0)
$Seed = 54321
$showSeed = $false

if (-not (Test-Path $PlotScript -PathType Leaf)) {
    throw "No s'ha trobat el script Python: $PlotScript"
}

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "No s'ha trobat Python al PATH. Activa l'entorn virtual abans d'executar aquest script."
}

$MapFiles = Get-ChildItem -LiteralPath $ResultsDir -Filter "SIM-L*-TEMP*-SEED$($Seed)_map.conf" -File -ErrorAction SilentlyContinue |
    Where-Object {
        $_.Name -match '^SIM-L(?<L>\d+)-TEMP(?<Temperature>\d+(?:\.\d+)?)-SEED'
        $LValues -contains [int]$Matches.L -and
        $Temperatures -contains [double]::Parse($Matches.Temperature, [Globalization.CultureInfo]::InvariantCulture)
    }
if (-not $MapFiles) {
    throw "No s'han trobat fitxers *_map.conf per seed=$Seed, L=$($LValues -join ', '), T=$($Temperatures -join ', ') a $ResultsDir"
}

Push-Location $ProjectDir
try {
    Write-Host "Generant grafics 3x3 per $($MapFiles.Count) fitxer(s) .conf amb seed=$Seed, L=$($LValues -join ', '), T=$($Temperatures -join ', ')"
    $PlotArgs = @('--seed', $Seed, '--lengths') + $LValues + @('--temperatures') + $Temperatures
    if (-not $showSeed) {
        $PlotArgs += '--hide-seed'
    }
    python $PlotScript @PlotArgs
    if ($LASTEXITCODE -ne 0) {
        throw "plotSeq_3x3.py ha fallat (exit code $LASTEXITCODE)."
    }
}
finally {
    Pop-Location
}
