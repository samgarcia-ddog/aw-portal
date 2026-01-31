# Script de Instalación Automatizada - AW Portal
# Windows Server 2022 + IIS
# Ejecutar como Administrador

param(
    [string]$InstallPath = "C:\apps\aw-portal",
    [string]$SiteName = "AW-Portal",
    [int]$Port = 80,
    [string]$AppPoolName = "AWPortalAppPool"
)

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  AW Portal - Script de Instalación" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Verificar ejecución como Administrador
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "ERROR: Este script debe ejecutarse como Administrador" -ForegroundColor Red
    Write-Host "Haz clic derecho en PowerShell y selecciona 'Ejecutar como administrador'" -ForegroundColor Yellow
    exit 1
}

Write-Host "[1/8] Verificando prerrequisitos..." -ForegroundColor Green

# Verificar Python
Write-Host "  - Verificando Python..." -NoNewline
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host " OK ($pythonVersion)" -ForegroundColor Green
} else {
    Write-Host " FALTA" -ForegroundColor Red
    Write-Host "    Instala Python 3.12+ desde https://www.python.org/downloads/" -ForegroundColor Yellow
    exit 1
}

# Verificar IIS
Write-Host "  - Verificando IIS..." -NoNewline
$iis = Get-WindowsFeature -Name Web-Server
if ($iis.Installed) {
    Write-Host " OK" -ForegroundColor Green
} else {
    Write-Host " INSTALANDO..." -ForegroundColor Yellow
    Install-WindowsFeature -name Web-Server -IncludeManagementTools
    Write-Host "    IIS instalado correctamente" -ForegroundColor Green
}

# Verificar ODBC Driver
Write-Host "  - Verificando ODBC Driver..." -NoNewline
$odbcDriver17 = Get-OdbcDriver | Where-Object { $_.Name -like "*ODBC Driver 17 for SQL Server*" }
$odbcDriver18 = Get-OdbcDriver | Where-Object { $_.Name -like "*ODBC Driver 18 for SQL Server*" }
if ($odbcDriver17 -or $odbcDriver18) {
    if ($odbcDriver17) {
        Write-Host " OK (Driver 17)" -ForegroundColor Green
    } else {
        Write-Host " OK (Driver 18)" -ForegroundColor Green
    }
} else {
    Write-Host " FALTA" -ForegroundColor Red
    Write-Host "    Descarga e instala ODBC Driver 17 o 18 desde:" -ForegroundColor Yellow
    Write-Host "    https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "[2/8] Verificando directorio de instalación..." -ForegroundColor Green
if (-not (Test-Path $InstallPath)) {
    Write-Host "  ERROR: El directorio $InstallPath no existe" -ForegroundColor Red
    Write-Host "  Copia los archivos del proyecto a esta ubicación primero" -ForegroundColor Yellow
    exit 1
}
Write-Host "  Directorio encontrado: $InstallPath" -ForegroundColor Green

Write-Host ""
Write-Host "[3/8] Creando entorno virtual de Python..." -ForegroundColor Green
Set-Location $InstallPath

if (Test-Path ".venv") {
    Write-Host "  Entorno virtual ya existe, omitiendo..." -ForegroundColor Yellow
} else {
    python -m venv .venv
    Write-Host "  Entorno virtual creado" -ForegroundColor Green
}

Write-Host ""
Write-Host "[4/8] Instalando dependencias de Python..." -ForegroundColor Green
& "$InstallPath\.venv\Scripts\python.exe" -m pip install --upgrade pip --quiet
& "$InstallPath\.venv\Scripts\pip.exe" install -r requirements.txt --quiet
Write-Host "  Dependencias instaladas correctamente" -ForegroundColor Green

Write-Host ""
Write-Host "[5/8] Verificando archivo .env..." -ForegroundColor Green
if (-not (Test-Path "$InstallPath\.env")) {
    Write-Host "  ADVERTENCIA: No se encontró archivo .env" -ForegroundColor Yellow
    if (Test-Path "$InstallPath\.env.example") {
        Copy-Item "$InstallPath\.env.example" "$InstallPath\.env"
        Write-Host "  Se creó .env desde .env.example" -ForegroundColor Green
        Write-Host "  IMPORTANTE: Edita $InstallPath\.env con tus credenciales" -ForegroundColor Yellow
    } else {
        Write-Host "  ERROR: No se encontró .env ni .env.example" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "  Archivo .env encontrado" -ForegroundColor Green
}

Write-Host ""
Write-Host "[6/8] Creando directorios de logs..." -ForegroundColor Green
$logDirs = @(
    "$InstallPath\logs",
    "C:\inetpub\temp\awportal"
)
foreach ($dir in $logDirs) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Write-Host "  Creado: $dir" -ForegroundColor Green
    } else {
        Write-Host "  Ya existe: $dir" -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "[7/8] Configurando IIS..." -ForegroundColor Green

# Importar módulo WebAdministration
Import-Module WebAdministration

# Crear Application Pool
Write-Host "  - Creando Application Pool..." -NoNewline
if (Test-Path "IIS:\AppPools\$AppPoolName") {
    Write-Host " Ya existe" -ForegroundColor Yellow
} else {
    New-WebAppPool -Name $AppPoolName | Out-Null
    Set-ItemProperty "IIS:\AppPools\$AppPoolName" -name managedRuntimeVersion -value ""
    Write-Host " OK" -ForegroundColor Green
}

# Crear o actualizar sitio web
Write-Host "  - Configurando sitio web..." -NoNewline
if (Test-Path "IIS:\Sites\$SiteName") {
    Write-Host " Ya existe, actualizando..." -ForegroundColor Yellow
    Set-ItemProperty "IIS:\Sites\$SiteName" -name physicalPath -value $InstallPath
    Set-ItemProperty "IIS:\Sites\$SiteName" -name applicationPool -value $AppPoolName
} else {
    New-WebSite -Name $SiteName `
        -Port $Port `
        -PhysicalPath $InstallPath `
        -ApplicationPool $AppPoolName | Out-Null
    Write-Host " OK" -ForegroundColor Green
}

Write-Host ""
Write-Host "[8/8] Configurando permisos..." -ForegroundColor Green
$identity = "IIS AppPool\$AppPoolName"

# Permisos de lectura en el directorio principal
icacls $InstallPath /grant "${identity}:(OI)(CI)RX" /T | Out-Null
Write-Host "  - Permisos de lectura: OK" -ForegroundColor Green

# Permisos de escritura en logs
icacls "$InstallPath\logs" /grant "${identity}:(OI)(CI)M" /T | Out-Null
icacls "C:\inetpub\temp\awportal" /grant "${identity}:(OI)(CI)M" /T | Out-Null
Write-Host "  - Permisos de escritura en logs: OK" -ForegroundColor Green

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Instalación Completada!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Próximos pasos:" -ForegroundColor Yellow
Write-Host "1. Edita el archivo .env con tus credenciales:" -ForegroundColor White
Write-Host "   notepad $InstallPath\.env" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Prueba la conexión a la base de datos:" -ForegroundColor White
Write-Host "   cd $InstallPath" -ForegroundColor Gray
Write-Host "   .venv\Scripts\activate" -ForegroundColor Gray
Write-Host "   python -c `"from app import get_conn; conn = get_conn(); print('Conexión OK'); conn.close()`"" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Inicia el sitio web:" -ForegroundColor White
Write-Host "   Start-WebSite -Name '$SiteName'" -ForegroundColor Gray
Write-Host ""
Write-Host "4. Accede a la aplicación:" -ForegroundColor White
Write-Host "   http://localhost:$Port" -ForegroundColor Gray
Write-Host ""
Write-Host "Logs disponibles en:" -ForegroundColor Yellow
Write-Host "  - IIS: C:\inetpub\temp\awportal\httpplatform-stdout.log" -ForegroundColor Gray
Write-Host "  - App: $InstallPath\logs\app.log" -ForegroundColor Gray
Write-Host ""
