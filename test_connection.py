"""
Script para probar la conexión a SQL Server
Ejecutar antes de desplegar en producción
"""
import os
import sys
from dotenv import load_dotenv
import pyodbc

# Configurar encoding para Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Cargar variables de entorno
load_dotenv()

def test_connection():
    """Prueba la conexión a SQL Server con la configuración del .env"""

    print("=" * 60)
    print("  Prueba de Conexión a SQL Server - AW Portal")
    print("=" * 60)
    print()

    # Leer configuración
    SERVER = os.environ.get("SQL_SERVER", "localhost")
    DATABASE = os.environ.get("SQL_DATABASE", "AdventureWorks2022")
    USER = os.environ.get("SQL_USER")
    PASSWORD = os.environ.get("SQL_PASSWORD")
    PORT = os.environ.get("SQL_PORT", "1433")
    DRIVER = os.environ.get("SQL_DRIVER", "ODBC Driver 17 for SQL Server")
    ENCRYPT = os.environ.get("SQL_ENCRYPT", "yes")
    TSCERT = os.environ.get("SQL_TRUSTCERT", "no")

    print(f"Configuración:")
    print(f"  Servidor:   {SERVER}:{PORT}")
    print(f"  Base Datos: {DATABASE}")
    print(f"  Usuario:    {USER if USER else 'Windows Authentication'}")
    print(f"  Driver:     {DRIVER}")
    print(f"  Encriptar:  {ENCRYPT}")
    print(f"  TrustCert:  {TSCERT}")
    print()

    # Construir connection string
    parts = [
        f"DRIVER={{{DRIVER}}}",
        f"SERVER={SERVER},{PORT}",
        f"DATABASE={DATABASE}",
        f"Encrypt={ENCRYPT}",
        f"TrustServerCertificate={TSCERT}",
        "ApplicationIntent=ReadWrite",
        "Connection Timeout=30"
    ]

    if USER and PASSWORD:
        parts.append(f"UID={USER}")
        parts.append(f"PWD={PASSWORD}")
    else:
        parts.append("Trusted_Connection=yes")

    connection_string = ";".join(parts)

    # Intentar conexión
    print("Intentando conectar...", end=" ", flush=True)

    try:
        # Conectar
        conn = pyodbc.connect(connection_string)
        print("✓ CONECTADO")
        print()

        # Ejecutar consulta de prueba
        cursor = conn.cursor()

        print("Ejecutando consultas de prueba...")
        print()

        # Test 1: Versión de SQL Server
        cursor.execute("SELECT @@VERSION AS Version")
        version = cursor.fetchone()[0]
        print(f"  SQL Server Version:")
        for line in version.split('\n'):
            if line.strip():
                print(f"    {line.strip()}")
        print()

        # Test 2: Nombre de la base de datos
        cursor.execute("SELECT DB_NAME() AS DatabaseName")
        db_name = cursor.fetchone()[0]
        print(f"  Base de Datos Actual: {db_name}")
        print()

        # Test 3: Verificar tabla Sales.SalesOrderDetail
        cursor.execute("""
            SELECT COUNT(*) as TotalRecords
            FROM Sales.SalesOrderDetail
        """)
        count = cursor.fetchone()[0]
        print(f"  Registros en Sales.SalesOrderDetail: {count:,}")
        print()

        # Test 4: Verificar permisos de lectura
        cursor.execute("""
            SELECT TOP 1
                SalesOrderID,
                SalesOrderDetailID,
                ProductID
            FROM Sales.SalesOrderDetail
        """)
        row = cursor.fetchone()
        print(f"  Prueba de Lectura: OK")
        print(f"    Ejemplo: SalesOrderID={row[0]}, DetailID={row[1]}, ProductID={row[2]}")
        print()

        # Cerrar conexión
        conn.close()

        print("=" * 60)
        print("  ✓ TODAS LAS PRUEBAS PASARON CORRECTAMENTE")
        print("=" * 60)
        print()
        print("La aplicación está lista para ser desplegada.")
        print()

        return True

    except pyodbc.Error as e:
        print("✗ ERROR")
        print()
        print("=" * 60)
        print("  ERROR DE CONEXIÓN")
        print("=" * 60)
        print()
        print(f"Detalles del error:")
        print(f"{str(e)}")
        print()

        print("Posibles soluciones:")
        print("  1. Verifica que el servidor SQL esté corriendo")
        print("  2. Verifica las credenciales en el archivo .env")
        print("  3. Verifica que el firewall permita conexiones al puerto", PORT)
        print("  4. Si usas SQL_ENCRYPT=yes, verifica el certificado SSL")
        print("  5. Verifica que el usuario tenga permisos en la base de datos")
        print()

        return False

    except Exception as e:
        print("✗ ERROR INESPERADO")
        print()
        print(f"Error: {str(e)}")
        print()
        return False

if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)
