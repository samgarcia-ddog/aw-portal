import os
import math
import pyodbc
from urllib.parse import quote_plus
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash

# Carga variables desde .env
load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET", "change-me")

# --- Configuración de SQL Server --------------------------------------------
SERVER   = os.environ.get("SQL_SERVER", "localhost")
DATABASE = os.environ.get("SQL_DATABASE", "AdventureWorks2022")
USER     = os.environ.get("SQL_USER")
PASSWORD = os.environ.get("SQL_PASSWORD")
PORT     = os.environ.get("SQL_PORT", "1433")
DRIVER   = os.environ.get("SQL_DRIVER", "ODBC Driver 17 for SQL Server")  # Driver ODBC
ENCRYPT  = os.environ.get("SQL_ENCRYPT", "yes")      # yes/no
TSCERT   = os.environ.get("SQL_TRUSTCERT", "no")     # yes/no

def get_conn():
    """Crea y devuelve una conexión a SQL Server."""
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
    cstr = ";".join(parts)
    return pyodbc.connect(cstr)

# --- Utilidades -------------------------------------------------------------
def to_int(val, default=None):
    try:
        return int(val)
    except Exception:
        return default

# --- Rutas ------------------------------------------------------------------
@app.route("/")
def index():
    return redirect(url_for("list_details"))

@app.route("/details")
def list_details():
    page = to_int(request.args.get("page", 1), 1)
    per_page = min(max(to_int(request.args.get("per_page", 25), 25), 5), 100)

    so_id = request.args.get("sales_order_id", "").strip()
    prod_id = request.args.get("product_id", "").strip()
    tracking = request.args.get("carrier_tracking", "").strip()

    filters, params = [], []
    if so_id:
        filters.append("d.SalesOrderID = ?")
        params.append(so_id)
    if prod_id:
        filters.append("d.ProductID = ?")
        params.append(prod_id)
    if tracking:
        filters.append("d.CarrierTrackingNumber LIKE ?")
        params.append(f"%{tracking}%")

    where_clause = "WHERE " + " AND ".join(filters) if filters else ""
    offset = (page - 1) * per_page

    count_sql = f"""
        SELECT COUNT(*) 
        FROM Sales.SalesOrderDetail d
        {where_clause}
    """
    data_sql = f"""
        SELECT d.SalesOrderID, d.SalesOrderDetailID, d.ProductID, p.Name AS ProductName,
               d.CarrierTrackingNumber, d.OrderQty, d.UnitPrice, 
               d.UnitPriceDiscount, d.LineTotal
        FROM Sales.SalesOrderDetail d
        JOIN Production.Product p ON p.ProductID = d.ProductID
        {where_clause}
        ORDER BY d.SalesOrderID DESC, d.SalesOrderDetailID DESC
        OFFSET ? ROWS FETCH NEXT ? ROWS ONLY;
    """

    with get_conn() as conn:
        cur = conn.cursor()
        total = cur.execute(count_sql, params).fetchval()
        rows = cur.execute(data_sql, params + [offset, per_page]).fetchall()

    total_pages = max(1, math.ceil(total / per_page))
    return render_template(
        "detail_list.html",
        rows=rows,
        page=page,
        per_page=per_page,
        total=total,
        total_pages=total_pages,
        q={"sales_order_id": so_id, "product_id": prod_id, "carrier_tracking": tracking}
    )

@app.route("/details/new", methods=["GET", "POST"])
def create_detail():
    if request.method == "POST":
        form = request.form
        SalesOrderID = to_int(form.get("SalesOrderID"))
        ProductID = to_int(form.get("ProductID"))
        OrderQty = to_int(form.get("OrderQty"))
        UnitPrice = float(form.get("UnitPrice") or 0)
        UnitPriceDiscount = float(form.get("UnitPriceDiscount") or 0)
        CarrierTrackingNumber = (form.get("CarrierTrackingNumber") or "").strip() or None

        with get_conn() as conn:
            cur = conn.cursor()
            next_id = cur.execute("""
                SELECT ISNULL(MAX(SalesOrderDetailID), 0) + 1
                FROM Sales.SalesOrderDetail
                WHERE SalesOrderID = ?
            """, (SalesOrderID,)).fetchval()

            cur.execute("""
                INSERT INTO Sales.SalesOrderDetail
                    (SalesOrderID, SalesOrderDetailID, CarrierTrackingNumber,
                     OrderQty, ProductID, UnitPrice, UnitPriceDiscount, rowguid, ModifiedDate)
                VALUES (?, ?, ?, ?, ?, ?, ?, NEWID(), GETDATE())
            """, (SalesOrderID, next_id, CarrierTrackingNumber,
                  OrderQty, ProductID, UnitPrice, UnitPriceDiscount))
            conn.commit()

        flash("Detalle creado correctamente.", "success")
        return redirect(url_for("edit_detail",
                                sales_order_id=SalesOrderID,
                                sales_order_detail_id=next_id))

    return render_template("detail_form.html", mode="create", row=None)

@app.route("/details/<int:sales_order_id>/<int:sales_order_detail_id>", methods=["GET", "POST"])
def edit_detail(sales_order_id, sales_order_detail_id):
    if request.method == "POST":
        form = request.form
        CarrierTrackingNumber = (form.get("CarrierTrackingNumber") or "").strip() or None
        OrderQty = to_int(form.get("OrderQty"))
        UnitPrice = float(form.get("UnitPrice") or 0)
        UnitPriceDiscount = float(form.get("UnitPriceDiscount") or 0)
        ProductID = to_int(form.get("ProductID"))

        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                UPDATE Sales.SalesOrderDetail
                SET CarrierTrackingNumber = ?, OrderQty = ?, UnitPrice = ?, 
                    UnitPriceDiscount = ?, ProductID = ?, ModifiedDate = GETDATE()
                WHERE SalesOrderID = ? AND SalesOrderDetailID = ?
            """, (CarrierTrackingNumber, OrderQty, UnitPrice, UnitPriceDiscount,
                  ProductID, sales_order_id, sales_order_detail_id))
            conn.commit()

        flash("Detalle actualizado correctamente.", "success")
        return redirect(url_for("edit_detail",
                                sales_order_id=sales_order_id,
                                sales_order_detail_id=sales_order_detail_id))

    with get_conn() as conn:
        cur = conn.cursor()
        row = cur.execute("""
            SELECT SalesOrderID, SalesOrderDetailID, ProductID, CarrierTrackingNumber,
                   OrderQty, UnitPrice, UnitPriceDiscount, LineTotal
            FROM Sales.SalesOrderDetail
            WHERE SalesOrderID = ? AND SalesOrderDetailID = ?
        """, (sales_order_id, sales_order_detail_id)).fetchone()
        if not row:
            flash("Registro no encontrado.", "warning")
            return redirect(url_for("list_details"))

    return render_template("detail_form.html", mode="edit", row=row)

@app.route("/details/<int:sales_order_id>/<int:sales_order_detail_id>/delete", methods=["POST"])
def delete_detail(sales_order_id, sales_order_detail_id):
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute("""
            DELETE FROM Sales.SalesOrderDetail
            WHERE SalesOrderID = ? AND SalesOrderDetailID = ?
        """, (sales_order_id, sales_order_detail_id))
        conn.commit()
    flash("Detalle eliminado.", "info")
    return redirect(url_for("list_details"))

if __name__ == "__main__":
    # NOTA: Para producción, usar server.py con Waitress
    # Solo para desarrollo local
    debug_mode = os.environ.get("FLASK_DEBUG", "False").lower() == "true"
    app.run(host="0.0.0.0", port=8000, debug=debug_mode)

