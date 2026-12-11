# Paràmetres
$MCTOTValues = @(20000, 18000, 16000, 14000, 12000, 10000, 8000, 6000, 4000, 2000)
$Temperature = 3.0
$LValues = @(16, 64, 256)
$Seed = 54321
$PauseBetweenRunsSeconds = 2

$ProjectDir = Split-Path -Parent $PSScriptRoot
$Exe = Join-Path $PSScriptRoot 'IsingSeq.exe'
$ResultsDir = Join-Path $PSScriptRoot 'resultsSeq'
$InvariantCulture = [Globalization.CultureInfo]::InvariantCulture

if (-not (Test-Path -LiteralPath $Exe -PathType Leaf)) {
    throw "No s'ha trobat l'executable nou: $Exe. Compila 2.5/IsingSeq.f90 abans d'executar aquest script."
}
if (-not (Test-Path -LiteralPath $ResultsDir -PathType Container)) {
    New-Item -ItemType Directory -Path $ResultsDir | Out-Null
}

$TemperatureString = ([double]$Temperature).ToString('F3', $InvariantCulture)
$TemperatureFileString = $TemperatureString.Replace('.', '_')
$OutputCsv = Join-Path $PSScriptRoot "temps_execucio_T${TemperatureFileString}_SEED${Seed}.csv"
$Rows = [System.Collections.Generic.List[object]]::new()
Push-Location $ProjectDir
try {
    foreach ($L in $LValues) {
        foreach ($MCTOT in $MCTOTValues) {
            $LogName = "logIsingSeq-L${L}-TEMP${TemperatureString}-MCTOT${MCTOT}-SEED${Seed}.out"
            $LogPath = Join-Path $PSScriptRoot $LogName
            $TimePattern = 'CPUTIME\s*=\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][+-]?\d+)?)'
            $TimeMatch = $null
            if (Test-Path -LiteralPath $LogPath -PathType Leaf) {
                $LogContent = Get-Content -LiteralPath $LogPath -Raw
                $TimeMatch = [regex]::Match($LogContent, $TimePattern)
            }

            if (-not $TimeMatch -or -not $TimeMatch.Success) {
                Write-Host "Executant L=$L, T=$TemperatureString, MCTOT=$MCTOT, SEED=$Seed"
                & $Exe $L $TemperatureString $MCTOT $Seed
                if ($LASTEXITCODE -ne 0) {
                    throw "IsingSeq.exe ha fallat (exit code $LASTEXITCODE) per L=$L, T=$TemperatureString, MCTOT=$MCTOT."
                }
                if (-not (Test-Path -LiteralPath $LogPath -PathType Leaf)) {
                    throw "No s'ha generat el log esperat: $LogPath"
                }
                $LogContent = Get-Content -LiteralPath $LogPath -Raw
                $TimeMatch = [regex]::Match($LogContent, $TimePattern)
                if (-not $TimeMatch.Success) {
                    throw "No s'ha trobat CPUTIME al log: $LogPath"
                }
            }
            else {
                Write-Host "Reutilitzant el temps existent de $LogName"
            }
            $CpuTime = [double]::Parse($TimeMatch.Groups[1].Value, $InvariantCulture)
            $Rows.Add([pscustomobject]@{
                L = $L
                Temperature = $TemperatureString
                MCTOT = $MCTOT
                Seed = $Seed
                CPUTimeSeconds = $CpuTime.ToString('R', $InvariantCulture)
            })
            Write-Host ("CPUTIME = {0} s" -f $CpuTime)

            if ($PauseBetweenRunsSeconds -gt 0) {
                Start-Sleep -Seconds $PauseBetweenRunsSeconds
            }
        }
    }
}
finally {
    Pop-Location
}

$Rows | Export-Csv -LiteralPath $OutputCsv -NoTypeInformation -Encoding UTF8
Write-Host "Dades desades a: $OutputCsv"
