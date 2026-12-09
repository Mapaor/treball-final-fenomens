[CmdletBinding(SupportsShouldProcess = $true)]
param()

# Filtre de noms dins de 2.2b
$MCINI = 1000
$MCD = 100

$suffixPattern = [regex]::Escape("_MCINI${MCINI}_MCD${MCD}")
$pattern = "${suffixPattern}\.(png|txt)$"

$files = Get-ChildItem -LiteralPath $PSScriptRoot -File |
    Where-Object { $_.Name -match $pattern }

if (-not $files) {
    Write-Host "No s'han trobat fitxers PNG o TXT per a MCINI=$MCINI, MCD=$MCD."
    return
}

foreach ($file in $files) {
    if ($PSCmdlet.ShouldProcess($file.FullName, 'Eliminar fitxer generat')) {
        Remove-Item -LiteralPath $file.FullName -Force
        Write-Host "Eliminat: $($file.Name)"
    }
}
