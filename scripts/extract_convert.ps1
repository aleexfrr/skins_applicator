# === CONFIGURACIÓN DE RUTAS DINÁMICAS ===

$VpkPath = "${env:ProgramFiles(x86)}\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\pak01_dir.vpk"

# Carpeta base: misma carpeta donde está el script
$BaseDir = Split-Path -Parent $MyInvocation.MyCommand.Definition

# Rutas relativas desde la carpeta del script
$ExtraidoDir = Join-Path $BaseDir "extraido"
$FiltradosDir = Join-Path $BaseDir "filtrados"
$ExportDir = Join-Path $BaseDir "exportados"
$Source2Viewer = Join-Path $BaseDir "publish\Source2Viewer-CLI.exe"


# === CREACIÓN DE RUTAS SI NO EXISTEN ===
foreach ($dir in @($ExtraidoDir, $FiltradosDir, $ExportDir)) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir | Out-Null
    }
}

# === EXTRACCIÓN DE CONTENIDO DEL VPK ===
Write-Host "* Extrayendo archivos del VPK..." -ForegroundColor Yellow
& "$Source2Viewer" -i "$VpkPath" -o "$ExtraidoDir"

# === FILTRAR ARCHIVOS .VTEX_C DENTRO DE "paints/" ===
Write-Host "* Filtrando archivos de paints/..." -ForegroundColor Yellow
Get-ChildItem -Recurse -Path $ExtraidoDir -Filter *.vtex_c |
    Where-Object { $_.FullName -like "*materials\models\weapons\customization\paints\*" } |
    ForEach-Object {
        $dest = Join-Path $FiltradosDir $_.Name
        Copy-Item $_.FullName -Destination $dest
    }

# === CONVERSIÓN DE VTEX_C A PNG ===
Write-Host "* Convirtiendo archivos a PNG..." -ForegroundColor Yellow
Get-ChildItem -Path $FiltradosDir -Filter *.vtex_c |
    ForEach-Object {
        $outputPng = Join-Path $ExportDir ($_.BaseName + ".png")
        Write-Host "* Exportando $($_.Name) a $outputPng..."
        & "$Source2Viewer" -i $_.FullName -o $outputPng
    }

# === LIMPIEZA ===
Write-Host "* Limpiando archivos temporales..." -ForegroundColor Yellow
Remove-Item -Recurse -Force $ExtraidoDir

Write-Host "`n* Proceso completado. PNGs guardados en: $ExportDir" -ForegroundColor Yellow