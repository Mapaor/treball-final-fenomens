# Parametres
$LValues = @(64)
$Temperatures = @(0.8,2.0)
$showSeed = $true
$Seed = 38920 # Filtre

$ProjectDir = Split-Path -Parent $PSScriptRoot
$PlotScript = Join-Path $ProjectDir 'plotSeq.py'

if (-not (Test-Path $PlotScript -PathType Leaf)) {
    throw "No s'ha trobat el script Python: $PlotScript"
}

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "No s'ha trobat Python al PATH. Activa l'entorn virtual abans d'executar aquest script."
}

Push-Location $ProjectDir
try {
    foreach ($L in $LValues) {
        foreach ($Temperature in $Temperatures) {
            $TemperatureString = $Temperature.ToString('F3', [Globalization.CultureInfo]::InvariantCulture)
            $ResultFiles = Get-ChildItem -LiteralPath (Join-Path $ProjectDir 'resultsSeq') `
                -Filter "SIM-L$L-TEMP${TemperatureString}-SEED$($Seed)_EM.seq" -File
            if (-not $ResultFiles) {
                throw "No s'ha trobat cap fitxer de resultats per L=$L, T=$Temperature, seed=$Seed."
            }

            foreach ($ResultFile in $ResultFiles) {
                if ($ResultFile.BaseName -notmatch '-SEED(-?\d+)_EM$') {
                    throw "No s'ha pogut llegir la seed del fitxer $($ResultFile.Name)."
                }
                $FileSeed = [int]$Matches[1]

                Write-Host "Graficant resultats per L=$L, T=$Temperature, seed=$FileSeed"
                $PlotArgs = @($L, $Temperature, $FileSeed)
                if (-not $showSeed) {
                    $PlotArgs += '--hide-seed'
                }
                python $PlotScript @PlotArgs
                if ($LASTEXITCODE -ne 0) {
                    throw "plotSeq.py ha fallat (exit code $LASTEXITCODE) per L=$L, T=$Temperature, seed=$Seed."
                }
            }
        }
    }
}
finally {
    Pop-Location
}
