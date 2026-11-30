# Configura les simulacions que vols executar.
# Es provaran totes les combinacions de mides i temperatures.
$LValues = @(128)
$Temperatures = @(0.7, 2.0, 2.269, 2.6, 8.0)
$MCTOT = 20000
$Seed = 42302353
$PauseBetweenRunsSeconds = 2
$OMPThreads = 4

$ErrorActionPreference = 'Stop'
$ProjectDir = $PSScriptRoot
$Exe = Join-Path $ProjectDir 'IsingSeq.exe'
$ResultsDir = Join-Path $ProjectDir 'resultsSeq'
$AnimationScript = Join-Path $ProjectDir 'graficarSeq_anim.gnu'
$MultiplotScript = Join-Path $ProjectDir 'graficarSeq_3x3.gnu'

if (-not (Test-Path $Exe)) {
    throw "No s'ha trobat l'executable: $Exe"
}
if (-not (Get-Command gnuplot -ErrorAction SilentlyContinue)) {
    throw "No s'ha trobat gnuplot al PATH. Instal·la'l o afegeix-lo al PATH."
}

New-Item -ItemType Directory -Force -Path $ResultsDir | Out-Null
$env:OMP_NUM_THREADS = "$OMPThreads"
Push-Location $ProjectDir
try {
    foreach ($L in $LValues) {
        foreach ($Temperature in $Temperatures) {
            Write-Host "Executant IsingSeq: L=$L, T=$Temperature, MCTOT=$MCTOT, SEED=$Seed"
            & $Exe $L $Temperature $MCTOT $Seed
            if ($LASTEXITCODE -ne 0) {
                throw "IsingSeq.exe ha fallat (exit code $LASTEXITCODE) amb L=$L, T=$Temperature."
            }
            Start-Sleep -Seconds $PauseBetweenRunsSeconds
        }
    }

    Write-Host 'Generant GIFs per tots els fitxers *_map.conf de resultsSeq amb prioritat baixa...'
    $Gnuplot = Get-Command gnuplot -ErrorAction Stop
    $GnuplotProcess = Start-Process -FilePath $Gnuplot.Source `
        -ArgumentList @("`"$AnimationScript`"") `
        -WorkingDirectory $ProjectDir `
        -PassThru
    $GnuplotProcess.PriorityClass = 'BelowNormal'
    $GnuplotProcess.WaitForExit()
    if ($GnuplotProcess.ExitCode -ne 0) {
        throw "gnuplot ha fallat en generar els GIFs (exit code $($GnuplotProcess.ExitCode))."
    }

    Write-Host 'Generant multiplots 3x3 estàtics per tots els fitxers *_map.conf de resultsSeq...'
    $GnuplotProcess = Start-Process -FilePath $Gnuplot.Source `
        -ArgumentList @("`"$MultiplotScript`"") `
        -WorkingDirectory $ProjectDir `
        -PassThru
    $GnuplotProcess.PriorityClass = 'BelowNormal'
    $GnuplotProcess.WaitForExit()
    if ($GnuplotProcess.ExitCode -ne 0) {
        throw "gnuplot ha fallat en generar els multiplots (exit code $($GnuplotProcess.ExitCode))."
    }
}
finally {
    Pop-Location
}
