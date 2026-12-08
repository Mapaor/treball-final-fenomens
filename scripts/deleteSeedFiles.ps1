[CmdletBinding(SupportsShouldProcess = $true)]
param()

$Seed = 38920

$ProjectDir = Split-Path -Parent $PSScriptRoot
$TargetDirectories = @(
    (Join-Path $ProjectDir '1.1'),
    (Join-Path $ProjectDir 'resultsSeq')
)
$SeedPattern = '(?:^|[-_])SEED{0}(?=[_.-]|$)' -f [regex]::Escape([string]$Seed)

$FilesToDelete = foreach ($Directory in $TargetDirectories) {
    if (Test-Path -LiteralPath $Directory -PathType Container) {
        Get-ChildItem -LiteralPath $Directory -File |
            Where-Object { $_.Name -match $SeedPattern }
    }
}

if (-not $FilesToDelete) {
    Write-Host "No s'han trobat fitxers per a la seed $Seed."
    return
}

Write-Host "S'han trobat $($FilesToDelete.Count) fitxer(s) per a la seed $Seed."
foreach ($File in $FilesToDelete) {
    if ($PSCmdlet.ShouldProcess($File.FullName, "Eliminar fitxer de la seed $Seed")) {
        Remove-Item -LiteralPath $File.FullName -Force
    }
}
