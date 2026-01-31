# AW Portal - Guía de Instalación y Ejecución

## 📋 Prerequisitos

Antes de empezar, asegúrate de tener:

- ✅ Windows Server 2022 (o Windows 10/11)
- ✅ Python 3.12 instalado
- ✅ ODBC Driver 17 for SQL Server instalado
- ✅ Acceso a la base de datos AdventureWorks2022

---

## 🚀 Instalación Rápida

### Paso 1: Copiar archivos

Copia todos los archivos del proyecto a:
```
C:\apps\aw-portal
```

### Paso 2: Crear entorno virtual e instalar dependencias

Abre PowerShell como **Administrador** y ejecuta:

```powershell
# Ir al directorio del proyecto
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

### Paso 3: Verificar instalación

Verifica que las dependencias se instalaron correctamente:

```powershell
pip list
```

Deberías ver:
- flask (3.0.0)
- pyodbc (5.1.0)
- python-dotenv (1.0.1)
- waitress (3.0.0)
- ddtrace (2.x.x)

---

## ⚙️ Configuración

### El archivo `.env` ya está configurado

El archivo `.env` ya contiene la configuración de la base de datos:

```ini
SQL_SERVER=CLUSTERSQLPOC.poc.local
SQL_DATABASE=AdventureWorks2022
SQL_USER=sa
SQL_PASSWORD=Colombia01.
SQL_DRIVER=ODBC Driver 17 for SQL Server
```

**No necesitas modificar nada** a menos que cambien las credenciales.

---

## 🧪 Probar Conexión a Base de Datos

Antes de ejecutar la aplicación, prueba la conexión:

```powershell
cd C:\apps\aw-portal
.venv\Scripts\activate
python test_connection.py
```

**Resultado esperado:**
```
============================================================
  Prueba de Conexión a SQL Server - AW Portal
============================================================

Configuración:
  Servidor:   CLUSTERSQLPOC.poc.local:1433
  Base Datos: AdventureWorks2022
  Usuario:    sa
  Driver:     ODBC Driver 17 for SQL Server

Intentando conectar... ✓ CONECTADO

✓ TODAS LAS PRUEBAS PASARON CORRECTAMENTE
============================================================
```

---

## 🌐 Ejecutar la Aplicación

### Opción A: Servidor de Desarrollo (Pruebas)

Para pruebas rápidas:

```powershell
cd C:\apps\aw-portal
.venv\Scripts\activate
python app.py
```

La aplicación estará disponible en:
- http://localhost:8000
- http://127.0.0.1:8000

**Nota:** Presiona `Ctrl+C` para detener el servidor.

### Opción B: Servidor de Producción (Recomendado)

Para uso en producción:

```powershell
cd C:\apps\aw-portal
.venv\Scripts\activate
python server.py
```

La aplicación estará disponible en:
- http://localhost:8000
- http://[IP-DEL-SERVIDOR]:8000

---

## 🌍 Acceso desde Otros Equipos

### Ver la IP del servidor

```powershell
ipconfig
```

Busca la línea que dice **IPv4 Address** (ejemplo: `192.168.1.100`)

### Abrir puerto en el firewall

```powershell
# Abrir PowerShell como Administrador
New-NetFirewallRule -DisplayName "AW Portal" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow
```

### Compartir URL con usuarios

Los usuarios pueden acceder desde cualquier navegador a:
```
http://[IP-DEL-SERVIDOR]:8000
```

Ejemplo:
```
http://192.168.1.100:8000
```

---

## 📱 Usando la Aplicación

### Funcionalidades disponibles:

1. **Ver listado de órdenes**: Página principal muestra todos los detalles de órdenes
2. **Buscar**: Filtrar por ID de orden, ID de producto o número de tracking
3. **Crear**: Botón "Nuevo Detalle" para agregar registros
4. **Editar**: Click en cualquier registro para editarlo
5. **Eliminar**: Botón de eliminar en cada registro
6. **Paginación**: Navegar entre páginas de resultados

---

## 🛠️ Troubleshooting

### Error: "pyodbc no está instalado"

```powershell
cd C:\apps\aw-portal
.venv\Scripts\activate
pip install -r requirements.txt
```

### Error: "No se puede conectar a SQL Server"

1. Verifica que SQL Server esté corriendo
2. Verifica credenciales en el archivo `.env`
3. Ejecuta: `python test_connection.py` para ver el error detallado

### Error: "Puerto 8000 ya está en uso"

```powershell
# Ver qué proceso usa el puerto 8000
netstat -ano | findstr :8000

# Detener el proceso (reemplaza PID con el número que aparece)
taskkill /PID [PID] /F
```

### Error: "No se encuentra el archivo .env"

Verifica que el archivo `.env` existe en `C:\apps\aw-portal\`

---

## 🔄 Reiniciar la Aplicación

Para reiniciar la aplicación:

1. Presiona `Ctrl+C` en la terminal donde está corriendo
2. Vuelve a ejecutar: `python server.py`

---

## 📞 Soporte

Si encuentras problemas:

1. Revisa los logs en la consola donde está corriendo la aplicación
2. Ejecuta `python test_connection.py` para verificar la conexión a la base de datos
3. Verifica que el puerto 8000 esté abierto en el firewall

---

## 📝 Resumen de Comandos Rápidos

```powershell
# Instalación (solo la primera vez)
cd C:\apps\aw-portal
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# Probar conexión
python test_connection.py

# Ejecutar aplicación
python server.py

# Abrir puerto firewall (solo la primera vez)
New-NetFirewallRule -DisplayName "AW Portal" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow
```

---

**Versión:** 1.0.0
**Última actualización:** 2026-01-30
