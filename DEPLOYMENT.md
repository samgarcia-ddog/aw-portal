# 🚀 Guía de Deployment - AW Portal en Windows Server 2022

Esta guía te ayudará a instalar y configurar AW Portal en un servidor Windows Server 2022 con IIS.

---

## 📋 Prerrequisitos

### 1. Software Requerido

#### Python 3.12+
```powershell
# Descargar desde: https://www.python.org/downloads/
# Durante la instalación, marcar "Add Python to PATH"
```

#### ODBC Driver para SQL Server
```powershell
# Descargar desde: https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
# Instalar: msodbcsql.msi
# Versiones compatibles: ODBC Driver 17 o 18 for SQL Server
# La aplicación está configurada por defecto para Driver 17
```

#### IIS (Internet Information Services)
```powershell
# Abrir PowerShell como Administrador
Install-WindowsFeature -name Web-Server -IncludeManagementTools
```

#### HTTP Platform Handler para IIS
```powershell
# Descargar desde: https://www.iis.net/downloads/microsoft/httpplatformhandler
# Instalar: HttpPlatformHandler_amd64.msi
```

---

## 📁 Paso 1: Copiar Archivos al Servidor

### Opción A: Usando Git
```powershell
cd C:\apps
git clone <URL_DEL_REPOSITORIO> aw-portal
cd aw-portal
```

### Opción B: Copia Manual
```powershell
# Crear directorio
mkdir C:\apps\aw-portal

# Copiar archivos del proyecto a C:\apps\aw-portal
# Asegúrate de copiar:
# - app.py
# - server.py
# - requirements.txt
# - templates/
# - web.config
# - .env.example (renombrar a .env después)
```

---

## 🐍 Paso 2: Configurar Entorno Virtual de Python

```powershell
# Navegar al directorio del proyecto
cd C:\apps\aw-portal

# Crear entorno virtual
python -m venv .venv

# Activar entorno virtual
.venv\Scripts\activate

# Actualizar pip
python -m pip install --upgrade pip

# Instalar dependencias
pip install -r requirements.txt
```

**Verificar instalación:**
```powershell
pip list
# Deberías ver:
# flask==3.0.0
# pyodbc==5.1.0
# python-dotenv==1.0.1
# waitress==3.0.0
```

---

## ⚙️ Paso 3: Configurar Variables de Entorno

### Crear archivo .env

```powershell
# Si copiaste .env.example, renómbralo
ren .env.example .env

# Editar con Notepad
notepad .env
```

### Configuración del archivo .env

```ini
# Configuración de SQL Server (AJUSTAR A TU SERVIDOR)
SQL_SERVER=TU-SERVIDOR-SQL.dominio.local
SQL_DATABASE=AdventureWorks2022
SQL_USER=tu_usuario_sql
SQL_PASSWORD=tu_password_seguro
SQL_ENCRYPT=yes
SQL_TRUSTCERT=yes
SQL_PORT=1433
SQL_DRIVER=ODBC Driver 17 for SQL Server

# Flask Secret Key (Generar uno nuevo para producción)
FLASK_SECRET=6747a972df6be2a02524db5bba9d73b767699e95ef5c20f8a5f90ba6425442b6
FLASK_DEBUG=false

# APM Monitoring (Opcional - Dejar vacío si no se usa)
S247_LICENSE_KEY=
APM_APP_NAME=aw-portal
SW_APM_SERVICE_KEY=
SW_APM_COLLECTOR=apm.collector.na-01.cloud.solarwinds.com
OTEL_SERVICE_NAME=aw-portal
INSTANA_AGENT_KEY=
INSTANA_APP_NAME=aw-portal
```

**⚠️ IMPORTANTE:**
- Cambia `SQL_SERVER` por tu servidor SQL real
- Cambia `SQL_USER` y `SQL_PASSWORD` por credenciales válidas
- Genera un nuevo `FLASK_SECRET` único para producción:
  ```powershell
  python -c "import secrets; print(secrets.token_hex(32))"
  ```

---

## 🧪 Paso 4: Probar la Aplicación Localmente

```powershell
# Activar entorno virtual si no está activo
.venv\Scripts\activate

# Probar con servidor de desarrollo
python app.py
```

**Verificar:**
- Abrir navegador: `http://localhost:8000`
- Deberías ver la lista de detalles de órdenes

**Probar con servidor de producción (Waitress):**
```powershell
python server.py
```

Si funciona correctamente, presiona `Ctrl+C` para detener el servidor.

---

## 🌐 Paso 5: Configurar IIS

### 5.1 Crear Directorio de Logs

```powershell
mkdir C:\inetpub\temp\awportal
```

### 5.2 Crear Sitio Web en IIS

**Opción A: Usar GUI de IIS**

1. Abrir **Internet Information Services (IIS) Manager**
2. Clic derecho en **Sites** → **Add Website**
3. Configurar:
   - **Site name:** AW-Portal
   - **Physical path:** `C:\apps\aw-portal`
   - **Port:** 80 (o el que prefieras)
   - **Host name:** (opcional, ej: awportal.tudominio.local)
4. Clic en **OK**

**Opción B: Usar PowerShell**

```powershell
Import-Module WebAdministration

New-WebSite -Name "AW-Portal" `
    -Port 80 `
    -PhysicalPath "C:\apps\aw-portal" `
    -ApplicationPool "DefaultAppPool"
```

### 5.3 Configurar Application Pool

```powershell
# Crear Application Pool dedicado (Recomendado)
New-WebAppPool -Name "AWPortalAppPool"

# Configurar el sitio para usar el nuevo pool
Set-ItemProperty IIS:\Sites\AW-Portal -name applicationPool -value AWPortalAppPool

# Configurar el pool para "No Managed Code"
Set-ItemProperty IIS:\AppPools\AWPortalAppPool -name managedRuntimeVersion -value ""
```

### 5.4 Verificar web.config

El archivo `web.config` ya está incluido en el proyecto. Verifica que las rutas sean correctas:

```xml
<!-- C:\apps\aw-portal\web.config -->
<httpPlatform processPath="C:\apps\aw-portal\.venv\Scripts\python.exe"
              arguments="C:\apps\aw-portal\server.py"
              stdoutLogEnabled="true"
              stdoutLogFile="C:\inetpub\temp\awportal\httpplatform-stdout.log">
```

---

## 🔒 Paso 6: Configurar Permisos

```powershell
# Dar permisos al Application Pool Identity
icacls "C:\apps\aw-portal" /grant "IIS AppPool\AWPortalAppPool:(OI)(CI)RX" /T

# Permisos de escritura para logs
icacls "C:\apps\aw-portal\logs" /grant "IIS AppPool\AWPortalAppPool:(OI)(CI)M" /T
icacls "C:\inetpub\temp\awportal" /grant "IIS AppPool\AWPortalAppPool:(OI)(CI)M" /T
```

---

## 🚀 Paso 7: Iniciar el Sitio

```powershell
# Iniciar el sitio web
Start-WebSite -Name "AW-Portal"

# Verificar estado
Get-WebSite -Name "AW-Portal"
```

**Probar en navegador:**
```
http://localhost
# o
http://IP-DEL-SERVIDOR
# o
http://awportal.tudominio.local
```

---

## 🔍 Paso 8: Verificación y Troubleshooting

### Verificar Logs

```powershell
# Ver logs de IIS/HTTP Platform Handler
notepad C:\inetpub\temp\awportal\httpplatform-stdout.log

# Ver logs de la aplicación
notepad C:\apps\aw-portal\logs\app.log
```

### Problemas Comunes

#### ❌ Error: "ODBC Driver not found"
```powershell
# Verificar drivers ODBC instalados
Get-OdbcDriver
# Debe aparecer "ODBC Driver 17 for SQL Server" o "ODBC Driver 18 for SQL Server"
# La aplicación está configurada por defecto para usar Driver 17
```

#### ❌ Error: "Could not connect to SQL Server"
```powershell
# Usar el script de prueba incluido
cd C:\apps\aw-portal
.venv\Scripts\activate
python test_connection.py
```

#### ❌ Error 500 en el navegador
```powershell
# Ver detalles del error en los logs
Get-Content C:\inetpub\temp\awportal\httpplatform-stdout.log -Tail 50
```

#### ❌ El sitio no inicia
```powershell
# Reiniciar IIS
iisreset

# Reiniciar el Application Pool
Restart-WebAppPool -Name "AWPortalAppPool"
```

---

## 🔄 Paso 9: Actualizaciones Futuras

Cuando necesites actualizar la aplicación:

```powershell
# 1. Navegar al directorio
cd C:\apps\aw-portal

# 2. Detener el sitio
Stop-WebSite -Name "AW-Portal"

# 3. Activar entorno virtual
.venv\Scripts\activate

# 4. Actualizar código (git pull o copiar archivos)
git pull
# o copiar archivos manualmente

# 5. Actualizar dependencias si es necesario
pip install -r requirements.txt --upgrade

# 6. Reiniciar el sitio
Start-WebSite -Name "AW-Portal"
```

---

## 🛡️ Paso 10: Seguridad (Recomendado)

### Configurar HTTPS (SSL/TLS)

```powershell
# Obtener certificado SSL (Let's Encrypt, CA interna, etc.)
# Importar certificado en IIS
# Agregar binding HTTPS al sitio

New-WebBinding -Name "AW-Portal" -Protocol https -Port 443 -SslFlags 0

# Vincular certificado
# (Usar GUI de IIS: Site Bindings → HTTPS → Select Certificate)
```

### Restringir Acceso por IP (Opcional)

```powershell
# Instalar IP and Domain Restrictions
Install-WindowsFeature Web-IP-Security

# Permitir solo red interna (ejemplo: 192.168.1.0/24)
Add-WebConfigurationProperty -pspath 'MACHINE/WEBROOT/APPHOST/AW-Portal' `
    -filter "system.webServer/security/ipSecurity" `
    -name "." `
    -value @{ipAddress='192.168.1.0';subnetMask='255.255.255.0';allowed='true'}
```

---

## 📊 Monitoreo (Opcional)

Si usas APM (Application Performance Monitoring):

1. Configurar las variables en `.env`:
   - `S247_LICENSE_KEY`
   - `SW_APM_SERVICE_KEY`
   - `INSTANA_AGENT_KEY`

2. Instalar agentes correspondientes según tu herramienta de APM

---

## ✅ Checklist Final

- [ ] Python 3.12+ instalado
- [ ] ODBC Driver 17 o 18 para SQL Server instalado
- [ ] IIS instalado y funcionando
- [ ] HTTP Platform Handler instalado
- [ ] Archivos copiados a `C:\apps\aw-portal`
- [ ] Entorno virtual creado y dependencias instaladas
- [ ] Archivo `.env` configurado con credenciales correctas
- [ ] Variable `SQL_DRIVER` configurada según tu driver ODBC
- [ ] Conexión a SQL Server probada exitosamente con `test_connection.py`
- [ ] Sitio web creado en IIS
- [ ] Application Pool configurado
- [ ] Permisos configurados correctamente
- [ ] Sitio accesible desde navegador
- [ ] Logs funcionando correctamente
- [ ] HTTPS configurado (recomendado)

---

## 📞 Soporte

Si encuentras problemas, revisa:

1. **Logs de IIS:** `C:\inetpub\temp\awportal\httpplatform-stdout.log`
2. **Logs de aplicación:** `C:\apps\aw-portal\logs\app.log`
3. **Event Viewer de Windows:** Application y System logs

---

**¡Listo! Tu aplicación AW Portal debería estar funcionando en producción.** 🎉
