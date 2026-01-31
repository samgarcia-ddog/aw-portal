# AW Portal - Gestión de Órdenes de Venta

Portal web CRUD para gestionar detalles de órdenes de venta de la base de datos AdventureWorks en SQL Server.

## 📋 Descripción

AW Portal es una aplicación web Flask que permite realizar operaciones CRUD (Crear, Leer, Actualizar, Eliminar) sobre la tabla `Sales.SalesOrderDetail` de AdventureWorks 2022.

### Características

- ✅ Listado con paginación y búsqueda
- ✅ Crear nuevos detalles de orden
- ✅ Editar detalles existentes
- ✅ Eliminar detalles
- ✅ Interfaz responsive con Bootstrap 5
- ✅ Conexión segura a SQL Server con pyODBC
- ✅ Configuración mediante variables de entorno
- ✅ Listo para producción con Waitress WSGI

## 🚀 Inicio Rápido

### Desarrollo Local

```bash
# Clonar repositorio
git clone <URL>
cd aw-portal

# Crear entorno virtual
python -m venv .venv
source .venv/bin/activate  # En Windows: .venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tus credenciales

# Probar conexión a base de datos
python test_connection.py

# Ejecutar en modo desarrollo
python app.py
```

Abrir navegador en: http://localhost:8000

## 🖥️ Deployment en Producción

### Windows Server 2022 con IIS

#### Opción 1: Script Automatizado (Recomendado)

```powershell
# Copiar archivos del proyecto a C:\apps\aw-portal
# Ejecutar PowerShell como Administrador
cd C:\apps\aw-portal
.\install.ps1
```

#### Opción 2: Manual

Ver guía completa en [DEPLOYMENT.md](DEPLOYMENT.md)

## 📁 Estructura del Proyecto

```
aw-portal/
├── app.py                  # Aplicación Flask principal
├── server.py               # Servidor WSGI de producción (Waitress)
├── requirements.txt        # Dependencias Python
├── .env.example           # Plantilla de configuración
├── web.config             # Configuración IIS
├── test_connection.py     # Script de prueba de conexión
├── install.ps1            # Script de instalación automatizada
├── DEPLOYMENT.md          # Guía de deployment completa
├── templates/             # Plantillas HTML
│   ├── base.html
│   ├── detail_list.html
│   └── detail_form.html
└── logs/                  # Logs de aplicación
```

## ⚙️ Configuración

### Variables de Entorno (.env)

```ini
# SQL Server
SQL_SERVER=tu-servidor.dominio.local
SQL_DATABASE=AdventureWorks2022
SQL_USER=tu_usuario
SQL_PASSWORD=tu_password
SQL_ENCRYPT=yes
SQL_TRUSTCERT=yes
SQL_PORT=1433

# Flask
FLASK_SECRET=clave_secreta_aleatoria
FLASK_DEBUG=false  # true solo para desarrollo

# APM (Opcional)
S247_LICENSE_KEY=
APM_APP_NAME=aw-portal
```

## 🛠️ Stack Tecnológico

- **Backend:** Flask 3.0.0
- **Base de Datos:** Microsoft SQL Server 2022 (AdventureWorks)
- **Conexión DB:** pyODBC 5.1.0 (ODBC Driver 18)
- **Servidor Producción:** Waitress 3.0.0 (WSGI)
- **Frontend:** Jinja2 + Bootstrap 5.3.3
- **Configuración:** python-dotenv 1.0.1

## 🧪 Pruebas

### Probar Conexión a Base de Datos

```bash
python test_connection.py
```

Este script verifica:
- ✓ Conexión al servidor SQL
- ✓ Acceso a la base de datos
- ✓ Permisos de lectura en tablas
- ✓ Versión de SQL Server

## 📝 Requisitos

### Software

- Python 3.12 o superior
- ODBC Driver 18 for SQL Server
- SQL Server con base de datos AdventureWorks2022

### Para Producción (Windows)

- Windows Server 2022 (o similar)
- IIS (Internet Information Services)
- HTTP Platform Handler para IIS

## 🔒 Seguridad

- ✅ Consultas SQL parametrizadas (previene SQL injection)
- ✅ Variables de entorno para credenciales
- ✅ Archivo .env excluido del control de versiones
- ✅ Secret key para sesiones Flask
- ✅ Conexión encriptada a SQL Server
- ⚠️ Configurar HTTPS en producción (recomendado)

## 📊 Rutas de la Aplicación

| Ruta | Método | Descripción |
|------|--------|-------------|
| `/` | GET | Redirección a `/details` |
| `/details` | GET | Lista de detalles con búsqueda y paginación |
| `/details/new` | GET, POST | Crear nuevo detalle |
| `/details/<id>/<detail_id>` | GET, POST | Editar detalle |
| `/details/<id>/<detail_id>/delete` | POST | Eliminar detalle |

## 🐛 Troubleshooting

### Error: "ODBC Driver not found"

```bash
# Verificar drivers instalados
odbcinst -q -d  # Linux/Mac
Get-OdbcDriver  # Windows PowerShell

# Debe aparecer "ODBC Driver 18 for SQL Server"
```

### Error: "Could not connect to SQL Server"

1. Verifica que SQL Server esté corriendo
2. Verifica credenciales en `.env`
3. Verifica firewall (puerto 1433)
4. Prueba con: `python test_connection.py`

### Error 500 en producción

Ver logs:
- IIS: `C:\inetpub\temp\awportal\httpplatform-stdout.log`
- App: `C:\apps\aw-portal\logs\app.log`

## 📚 Documentación Adicional

- [Guía de Deployment](DEPLOYMENT.md) - Instrucciones detalladas para Windows Server 2022
- [Flask Documentation](https://flask.palletsprojects.com/)
- [pyODBC Documentation](https://github.com/mkleehammer/pyodbc/wiki)

## 📄 Licencia

Este proyecto es para uso interno. Todos los derechos reservados.

## 👥 Soporte

Para problemas o consultas, contacta al equipo de desarrollo.

---

**Versión:** 1.0.0
**Última actualización:** 2026-01-30
