# PARAMETRES
$LValues = @(32)
$Temperatures = @(1.0, 1.8, 2.0, 2.269, 3.5, 8.0)
$MCTOT = 20000
$Seed = 241
$OMPThreads = 4

$PauseBetweenRunsSeconds = 2  # Perquè el processador no rebenti
$ProjectDir = Split-Path -Parent $PSScriptRoot
$Exe = Join-Path $ProjectDir 'IsingSeq.exe'

if (-not (Test-Path $Exe)) {
    throw "No s'ha trobat l'executable: $Exe"
}

$env:OMP_NUM_THREADS = "$OMPThreads"
Push-Location $ProjectDir
try {
    foreach ($L in $LValues) {
        foreach ($Temperature in $Temperatures) {
            Write-Host "Executant IsingSeq per L=$L, T=$Temperature"
            & $Exe $L $Temperature $MCTOT $Seed
            if ($LASTEXITCODE -ne 0) {
                throw "IsingSeq.exe ha fallat (exit code $LASTEXITCODE) per L=$L, T=$Temperature."
            }
            Start-Sleep -Seconds $PauseBetweenRunsSeconds
        }
    }
}
finally {
    Pop-Location
}
