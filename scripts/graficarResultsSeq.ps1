# Parametres
$LValues = @(64)
$Temperatures = @(0.5)

$ProjectDir = Split-Path -Parent $PSScriptRoot
$PlotScript = Join-Path $ProjectDir 'plotSeq.py'

if (-not (Test-Path $PlotScript)) {
    throw "No s'ha trobat el script Python: $PlotScript"
}

Push-Location $ProjectDir
try {
    foreach ($L in $LValues) {
        foreach ($Temperature in $Temperatures) {
            $TemperatureString = '{0:F3}' -f $Temperature
            $ResultFile = Join-Path $ProjectDir "resultsSeq/SIM-L$L-TEMP${TemperatureString}_EM.seq"
            if (-not (Test-Path $ResultFile -PathType Leaf)) {
                throw "No s'ha trobar cap fitxer de resultats per L=$L, T=$Temperature."
            }

            Write-Host "Graficant resultats per L=$L, T=$Temperature"
            & python $PlotScript $L $Temperature
            if ($LASTEXITCODE -ne 0) {
                throw "plotSeq.py ha fallat (exit code $LASTEXITCODE) per L=$L, T=$Temperature."
            }
        }
    }
}
finally {
    Pop-Location
}
