# OBJECTIU: per una L donada les cobres de diferents T

# Parametres
$LValue = 256
$Temperatures = (0.8,2.0,2.269,3.0,8.0)
$Seed = 54321
$showSeed = $false
$graficarNormals = $false
$graficarAmpliat = $false
$ultimesPasses = 30
$graficarRang = $true
$passesIn = 0
$passesOut = 750

$ProjectDir = Split-Path -Parent $PSScriptRoot
$PlotScript = Join-Path $ProjectDir 'plotSeq.py'
$PlotAmpliatScript = Join-Path $ProjectDir 'plotSeqAmpliat.py'
$PlotInicialScript = Join-Path $ProjectDir 'plotSeqInicial.py'

if ($passesOut -le $passesIn) {
    throw "passesOut ($passesOut) ha de ser superior a passesIn ($passesIn)."
}

if ($graficarRang -and -not (Test-Path $PlotInicialScript -PathType Leaf)) {
    throw "No s'ha trobat el script Python: $PlotInicialScript"
}

if ($graficarNormals -and -not (Test-Path $PlotScript -PathType Leaf)) {
    throw "No s'ha trobat el script Python: $PlotScript"
}

if ($graficarAmpliat -and -not (Test-Path $PlotAmpliatScript -PathType Leaf)) {
    throw "No s'ha trobat el script Python: $PlotAmpliatScript"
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

                if ($graficarNormals) {
                    Write-Host "Graficant resultats per L=$L, T=$Temperature, seed=$FileSeed"
                    $PlotArgs = @($L, $Temperature, $FileSeed)
                    if (-not $showSeed) {
                        $PlotArgs += '--hide-seed'
                    }
                    python $PlotScript @PlotArgs
                    if ($LASTEXITCODE -ne 0) {
                        throw "plotSeq.py ha fallat (exit code $LASTEXITCODE) per L=$L, T=$Temperature, seed=$FileSeed."
                    }
                }

                if ($graficarAmpliat) {
                    Write-Host "Graficant les ultimes $ultimesPasses passes per L=$L, T=$Temperature, seed=$FileSeed"
                    $PlotAmpliatArgs = @($L, $Temperature, $FileSeed, '--last-passes', $ultimesPasses)
                    if (-not $showSeed) {
                        $PlotAmpliatArgs += '--hide-seed'
                    }
                    python $PlotAmpliatScript @PlotAmpliatArgs
                    if ($LASTEXITCODE -ne 0) {
                        throw "plotSeqAmpliat.py ha fallat (exit code $LASTEXITCODE) per L=$L, T=$Temperature, seed=$FileSeed."
                    }
                }

                if ($graficarRang) {
                    Write-Host "Graficant passes entre $passesIn i $passesOut per L=$L, T=$Temperature, seed=$FileSeed"
                    $PlotInicialArgs = @($L, $Temperature, $FileSeed, '--passes-in', $passesIn, '--passes-out', $passesOut)
                    if (-not $showSeed) {
                        $PlotInicialArgs += '--hide-seed'
                    }
                    python $PlotInicialScript @PlotInicialArgs
                    if ($LASTEXITCODE -ne 0) {
                        throw "plotSeqInicial.py ha fallat (exit code $LASTEXITCODE) per L=$L, T=$Temperature, seed=$FileSeed."
                    }
                }
            }
        }
    }
}
finally {
    Pop-Location
}
