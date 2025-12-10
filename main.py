import flet as ft
import sqlite3
import json
import os
import matplotlib.pyplot as plt
from io import BytesIO
import base64
from datetime import datetime, date
import uuid
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

# Clase para gestionar los datos
class DatosVerdeVida:
    def __init__(self):
        self.db_file = "verdevida.db"
        self.iva_rate = 0.16  # 16% IVA para México
        self.inicializar_base_datos()

    def inicializar_base_datos(self):
        """Crea las tablas e inserta datos iniciales si la base de datos no existe."""
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()

            # Crear tablas
            cursor.executescript("""
                CREATE TABLE IF NOT EXISTS sucursales (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL UNIQUE
                );

                CREATE TABLE IF NOT EXISTS productos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    precio REAL NOT NULL,
                    stock INTEGER NOT NULL,
                    categoria TEXT NOT NULL,
                    sucursal_id INTEGER,
                    FOREIGN KEY (sucursal_id) REFERENCES sucursales(id)
                );

                CREATE TABLE IF NOT EXISTS clientes (
                    id TEXT PRIMARY KEY,
                    nombre TEXT NOT NULL,
                    correo TEXT NOT NULL,
                    genero TEXT NOT NULL,
                    telefono TEXT NOT NULL,
                    direccion TEXT NOT NULL,
                    fecha_registro TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS ventas (
                    id TEXT PRIMARY KEY,
                    sucursal_id INTEGER,
                    cliente_id TEXT,
                    fecha TEXT NOT NULL,
                    status TEXT NOT NULL,
                    subtotal REAL NOT NULL,
                    FOREIGN KEY (sucursal_id) REFERENCES sucursales(id),
                    FOREIGN KEY (cliente_id) REFERENCES clientes(id)
                );

                CREATE TABLE IF NOT EXISTS venta_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    venta_id TEXT,
                    producto_id INTEGER,
                    cantidad INTEGER NOT NULL,
                    precio_unitario REAL NOT NULL,
                    importe REAL NOT NULL,
                    iva REAL NOT NULL,
                    total REAL NOT NULL,
                    FOREIGN KEY (venta_id) REFERENCES ventas(id),
                    FOREIGN KEY (producto_id) REFERENCES productos(id)
                );

                CREATE TABLE IF NOT EXISTS empleados (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    rol TEXT NOT NULL,
                    sucursal_id INTEGER,
                    FOREIGN KEY (sucursal_id) REFERENCES sucursales(id)
                );
            """)
            print("Tablas creadas exitosamente.")

            # Verificar y agregar datos iniciales
            cursor.execute("SELECT COUNT(*) FROM sucursales")
            if cursor.fetchone()[0] == 0:
                print("Insertando datos iniciales...")
                sucursales = [
                    ("Sucursal Centro",),
                    ("Sucursal Norte",),
                    ("Sucursal Sur",)
                ]
                cursor.executemany("INSERT INTO sucursales (nombre) VALUES (?)", sucursales)
                conn.commit()
                print("Sucursales insertadas:", sucursales)

                productos_centro = [
                    ("Manzana", 50.0, 200, "Fruta", 1),
                    ("Plátano", 40.0, 200, "Fruta", 1),
                    ("Fresa", 80.0, 200, "Fruta", 1),
                    ("Aguacate", 70.0, 200, "Fruta", 1),
                    ("Jitomate", 30.0, 200, "Verdura", 1),
                    ("Cebolla", 25.0, 200, "Verdura", 1)
                ]
                productos_norte = [
                    ("Manzana", 52.0, 1000, "Fruta", 2),
                    ("Plátano", 42.0, 1000, "Fruta", 2),
                    ("Fresa", 82.0, 1000, "Fruta", 2),
                    ("Aguacate", 72.0, 1000, "Fruta", 2),
                    ("Jitomate", 32.0, 1000, "Verdura", 2),
                    ("Cebolla", 27.0, 1000, "Verdura", 2)
                ]
                productos_sur = [
                    ("Manzana", 48.0, 1000, "Fruta", 3),
                    ("Plátano", 38.0, 1000, "Fruta", 3),
                    ("Fresa", 78.0, 1000, "Fruta", 3),
                    ("Aguacate", 68.0, 1000, "Fruta", 3),
                    ("Jitomate", 28.0, 1000, "Verdura", 3),
                    ("Cebolla", 23.0, 1000, "Verdura", 3)
                ]
                cursor.executemany(
                    "INSERT INTO productos (nombre, precio, stock, categoria, sucursal_id) VALUES (?, ?, ?, ?, ?)",
                    productos_centro + productos_norte + productos_sur
                )

                clientes = [
                    (str(uuid.uuid4()), "Juan Carlos Pérez", "juan.perez@email.com", "Masculino", "5512345678", "Av. Insurgentes 123, Ciudad de México", datetime.now().strftime("%Y-%m-%d")),
                    (str(uuid.uuid4()), "María Elena Gómez", "maria.gomez@email.com", "Femenino", "5543216789", "Calle Reforma 456, Guadalajara", datetime.now().strftime("%Y-%m-%d")),
                    (str(uuid.uuid4()), "Luis Fernando López", "luis.lopez@email.com", "Masculino", "5556781234", "Plaza Juárez 789, Monterrey", datetime.now().strftime("%Y-%m-%d")),
                    (str(uuid.uuid4()), "Ana Sofía Ruiz", "ana.ruiz@email.com", "Femenino", "5523456789", "Calle Morelos 101, Puebla", datetime.now().strftime("%Y-%m-%d")),
                    (str(uuid.uuid4()), "Carlos Alberto Sánchez", "carlos.sanchez@email.com", "Masculino", "5534567890", "Av. Chapultepec 202, Tijuana", datetime.now().strftime("%Y-%m-%d"))
                ]
                cursor.executemany(
                    "INSERT INTO clientes (id, nombre, correo, genero, telefono, direccion, fecha_registro) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    clientes
                )

                empleados = [
                    ("Ana López", "Directora General", None),
                    ("Juan Pérez", "Gerente de Ventas", None),
                    ("María Gómez", "Gerente de Inventario", None),
                    ("Luis Martínez", "Vendedor", 1),
                    ("Carla Ruiz", "Vendedora", 2),
                    ("Pedro Sánchez", "Encargado de Logística", 3)
                ]
                cursor.executemany(
                    "INSERT INTO empleados (nombre, rol, sucursal_id) VALUES (?, ?, ?)",
                    empleados
                )

                conn.commit()
                print("Datos iniciales insertados exitosamente.")
            else:
                print("La base de datos ya contiene datos, no se insertaron datos iniciales.")

            # Verificar las tablas creadas
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tablas = cursor.fetchall()
            print("Tablas en la base de datos:", [t[0] for t in tablas])

        except sqlite3.Error as e:
            print(f"Error al inicializar la base de datos: {e}")
        except Exception as e:
            print(f"Error inesperado: {e}")
        finally:
            if conn:
                conn.close()
                print("Conexión a la base de datos cerrada.")

    def agregar_cliente(self, nombre, correo, genero, telefono, direccion):
        cliente_id = str(uuid.uuid4())
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO clientes (id, nombre, correo, genero, telefono, direccion, fecha_registro)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (cliente_id, nombre, correo, genero, telefono, direccion, datetime.now().strftime("%Y-%m-%d"))
            )
            conn.commit()
            print(f"Cliente {nombre} agregado con ID: {cliente_id}")
        except sqlite3.Error as e:
            conn.rollback()
            print(f"Error al agregar cliente: {e}")
            return None
        finally:
            conn.close()
        return cliente_id

    def obtener_cliente(self, cliente_id):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM clientes WHERE id = ?", (cliente_id,))
        cliente = cursor.fetchone()
        conn.close()
        if cliente:
            return {
                "id": cliente[0],
                "nombre": cliente[1],
                "correo": cliente[2],
                "genero": cliente[3],
                "telefono": cliente[4],
                "direccion": cliente[5],
                "fecha_registro": cliente[6]
            }
        return None

    def agregar_venta(self, nombre_sucursal, cliente_id, productos, fecha_venta, status="Pendiente"):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()

        try:
            # Validar fecha
            fecha_venta_date = datetime.strptime(fecha_venta, "%Y-%m-%d").date()
            fecha_minima = date(2019, 1, 1)
            fecha_maxima = date.today()
            if not (fecha_minima <= fecha_venta_date <= fecha_maxima):
                return False, f"La fecha debe estar entre 2019-01-01 y {fecha_maxima.strftime('%Y-%m-%d')}"

            # Obtener ID de la sucursal
            cursor.execute("SELECT id FROM sucursales WHERE nombre = ?", (nombre_sucursal,))
            sucursal = cursor.fetchone()
            if not sucursal:
                return False, "Sucursal no encontrada"
            sucursal_id = sucursal[0]

            # Validar cliente
            cursor.execute("SELECT id FROM clientes WHERE id = ?", (cliente_id,))
            if not cursor.fetchone():
                return False, "Cliente no encontrado"

            # Procesar productos
            subtotal = 0
            items = []
            for item in productos:
                nombre_producto = item["producto"]
                cantidad = item["cantidad"]
                cursor.execute(
                    "SELECT id, precio, stock FROM productos WHERE nombre = ? AND sucursal_id = ?",
                    (nombre_producto, sucursal_id)
                )
                producto = cursor.fetchone()
                if not producto or producto[2] < cantidad:
                    return False, f"Producto {nombre_producto} no disponible o stock insuficiente"

                producto_id, precio_unitario, stock = producto
                importe = precio_unitario * cantidad
                iva = importe * self.iva_rate
                total = importe + iva
                subtotal += total
                items.append({
                    "producto_id": producto_id,
                    "producto": nombre_producto,
                    "cantidad": cantidad,
                    "precio_unitario": precio_unitario,
                    "importe": importe,
                    "iva": iva,
                    "total": total
                })

            # Insertar venta
            venta_id = str(uuid.uuid4())
            cursor.execute(
                """
                INSERT INTO ventas (id, sucursal_id, cliente_id, fecha, status, subtotal)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (venta_id, sucursal_id, cliente_id, fecha_venta, status, subtotal)
            )

            # Insertar items de la venta y actualizar stock
            for item in items:
                cursor.execute(
                    """
                    INSERT INTO venta_items (venta_id, producto_id, cantidad, precio_unitario, importe, iva, total)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        venta_id,
                        item["producto_id"],
                        item["cantidad"],
                        item["precio_unitario"],
                        item["importe"],
                        item["iva"],
                        item["total"]
                    )
                )
                cursor.execute(
                    "UPDATE productos SET stock = stock - ? WHERE id = ?",
                    (item["cantidad"], item["producto_id"])
                )

            conn.commit()
            self.generar_factura_pdf({"id": venta_id, "fecha": fecha_venta, "status": status, "subtotal": subtotal, "items": items}, cliente_id)
            print(f"Venta registrada con ID: {venta_id}")
            return True, f"Venta registrada exitosamente. Factura generada: factura_{venta_id}.pdf"
        except (ValueError, sqlite3.Error) as e:
            conn.rollback()
            print(f"Error al registrar venta: {str(e)}")
            return False, f"Error al registrar venta: {str(e)}"
        finally:
            conn.close()

    def actualizar_status_venta(self, venta_id, nuevo_status):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE ventas SET status = ? WHERE id = ?",
                (nuevo_status, venta_id)
            )
            if cursor.rowcount == 0:
                return False
            conn.commit()
            print(f"Status de venta {venta_id} actualizado a {nuevo_status}")
            return True
        except sqlite3.Error as e:
            conn.rollback()
            print(f"Error al actualizar status de venta: {e}")
            return False
        finally:
            conn.close()

    def obtener_ventas_por_fecha(self, sucursal=None, fecha_inicio=None, fecha_fin=None):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        query = """
            SELECT v.id, v.cliente_id, v.fecha, v.status, v.subtotal
            FROM ventas v
            JOIN sucursales s ON v.sucursal_id = s.id
            WHERE 1=1
        """
        params = []
        if sucursal:
            query += " AND s.nombre = ?"
            params.append(sucursal)
        if fecha_inicio:
            query += " AND v.fecha >= ?"
            params.append(fecha_inicio.strftime("%Y-%m-%d"))
        if fecha_fin:
            query += " AND v.fecha <= ?"
            params.append(fecha_fin.strftime("%Y-%m-%d"))

        cursor.execute(query, params)
        ventas = []
        for row in cursor.fetchall():
            venta_id = row[0]
            cursor.execute(
                """
                SELECT p.nombre, vi.cantidad, vi.precio_unitario, vi.importe, vi.iva, vi.total
                FROM venta_items vi
                JOIN productos p ON vi.producto_id = p.id
                WHERE vi.venta_id = ?
                """,
                (venta_id,)
            )
            items = [
                {
                    "producto": item[0],
                    "cantidad": item[1],
                    "precio_unitario": item[2],
                    "importe": item[3],
                    "iva": item[4],
                    "total": item[5]
                }
                for item in cursor.fetchall()
            ]
            ventas.append({
                "id": row[0],
                "cliente_id": row[1],
                "fecha": row[2],
                "status": row[3],
                "subtotal": row[4],
                "items": items
            })
        conn.close()
        return ventas

    def obtener_ventas_por_genero(self, sucursal=None, fecha_inicio=None, fecha_fin=None):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        query = """
            SELECT c.genero, SUM(v.subtotal)
            FROM ventas v
            JOIN clientes c ON v.cliente_id = c.id
            JOIN sucursales s ON v.sucursal_id = s.id
            WHERE 1=1
        """
        params = []
        if sucursal:
            query += " AND s.nombre = ?"
            params.append(sucursal)
        if fecha_inicio:
            query += " AND v.fecha >= ?"
            params.append(fecha_inicio.strftime("%Y-%m-%d"))
        if fecha_fin:
            query += " AND v.fecha <= ?"
            params.append(fecha_fin.strftime("%Y-%m-%d"))
        query += " GROUP BY c.genero"
        cursor.execute(query, params)
        ventas_por_genero = {"Masculino": 0, "Femenino": 0, "Otro": 0}
        for row in cursor.fetchall():
            ventas_por_genero[row[0]] = row[1] or 0
        conn.close()
        return ventas_por_genero

    def obtener_ventas_por_sucursal(self, fecha_inicio=None, fecha_fin=None):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        query = """
            SELECT s.nombre, SUM(v.subtotal)
            FROM ventas v
            JOIN sucursales s ON v.sucursal_id = s.id
            WHERE 1=1
        """
        params = []
        if fecha_inicio:
            query += " AND v.fecha >= ?"
            params.append(fecha_inicio.strftime("%Y-%m-%d"))
        if fecha_fin:
            query += " AND v.fecha <= ?"
            params.append(fecha_fin.strftime("%Y-%m-%d"))
        query += " GROUP BY s.nombre"
        cursor.execute(query, params)
        ventas_por_sucursal = {row[0]: row[1] or 0 for row in cursor.fetchall()}
        conn.close()
        return ventas_por_sucursal

    def obtener_inventario_por_sucursal(self):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT s.nombre, SUM(p.stock)
            FROM sucursales s
            LEFT JOIN productos p ON p.sucursal_id = s.id
            GROUP BY s.nombre
        """)
        resumen_inventario = {row[0]: row[1] or 0 for row in cursor.fetchall()}
        conn.close()
        return resumen_inventario

    def generar_factura_pdf(self, venta, cliente_id):
        cliente = self.obtener_cliente(cliente_id)
        if not cliente:
            return

        carpeta_facturas = os.path.join(os.path.dirname(__file__), "facturas")
        if not os.path.exists(carpeta_facturas):
            os.makedirs(carpeta_facturas)

        nombre_archivo = os.path.join(carpeta_facturas, f"factura_{venta['id']}.pdf")
        pdf = SimpleDocTemplate(nombre_archivo, pagesize=letter)
        elementos = []

        styles = getSampleStyleSheet()
        titulo_style = ParagraphStyle(
            name='Titulo',
            fontSize=20,
            alignment=1,
            spaceAfter=12
        )
        normal_style = ParagraphStyle(
            name='Normal',
            fontSize=12,
            spaceAfter=12
        )
        total_style = ParagraphStyle(
            name='Total',
            fontSize=14,
            fontName='Helvetica-Bold',
            alignment=2,
            spaceAfter=12
        )

        try:
            fecha_formateada = datetime.strptime(venta['fecha'], "%Y-%m-%d").strftime("%d/%m/%Y")
        except ValueError:
            fecha_formateada = date.today().strftime("%d/%m/%Y")
            print(f"Fecha inválida en factura {venta['id']}: {venta.get('fecha', 'sin fecha')}. Usando fecha por defecto.")

        elementos.append(Paragraph("Factura - VerdeVida", titulo_style))
        elementos.append(Spacer(1, 12))

        info_factura = [
            f"ID de Factura: {venta['id']}",
            f"Fecha: {fecha_formateada}",
            f"Cliente: {cliente['nombre']}",
            f"Dirección: {cliente['direccion']}",
            f"Teléfono: {cliente['telefono']}",
            f"Estado: {venta['status']}"
        ]
        elementos.append(Paragraph("<br/>".join(info_factura), normal_style))

        data = [["Producto", "Cantidad", "Precio Unitario ($)", "Importe ($)", "IVA ($)", "Total ($)"]]
        for item in venta["items"]:
            data.append([
                item["producto"],
                str(item["cantidad"]),
                f"{item['precio_unitario']:.2f}",
                f"{item['importe']:.2f}",
                f"{item['iva']:.2f}",
                f"{item['total']:.2f}"
            ])
        tabla = Table(data)
        tabla.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.green),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        elementos.append(tabla)

        elementos.append(Spacer(1, 12))
        elementos.append(Paragraph(f"Subtotal: ${venta['subtotal']:.2f}", normal_style))
        elementos.append(Paragraph(f"IVA (16%): ${(venta['subtotal'] * self.iva_rate):.2f}", normal_style))
        elementos.append(Paragraph(f"Total: ${sum(item['total'] for item in venta['items']):.2f}", total_style))

        pdf.build(elementos)

# Funciones para generar gráficos con Matplotlib
def generar_grafico_ventas_por_fecha(ventas):
    df = pd.DataFrame([(datetime.strptime(v["fecha"], "%Y-%m-%d").date(), v["subtotal"]) for v in ventas],
                      columns=["Fecha", "Total"])
    if df.empty:
        return None
    df = df.groupby("Fecha").sum().reset_index()
    plt.figure(figsize=(10, 4))
    plt.plot(df["Fecha"], df["Total"], marker='o', color='#4CAF50', linestyle='-', linewidth=2)
    plt.title("Ventas Totales por Fecha ($)", fontsize=14, pad=10)
    plt.xlabel("Fecha", fontsize=12)
    plt.ylabel("Total ($)", fontsize=12)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.xticks(df["Fecha"], [d.strftime("%Y-%m-%d") for d in df["Fecha"]], rotation=45)
    plt.tight_layout()
    buffer = BytesIO()
    plt.savefig(buffer, format="png", dpi=100)
    buffer.seek(0)
    imagen_png = buffer.getvalue()
    buffer.close()
    plt.close()
    return base64.b64encode(imagen_png).decode()

def generar_grafico_ventas_por_genero(ventas_por_genero):
    plt.figure(figsize=(6, 4))
    plt.bar(list(ventas_por_genero.keys()), list(ventas_por_genero.values()), color='#4CAF50')
    plt.title("Ventas por Género ($)", fontsize=14, pad=10)
    plt.xlabel("Género", fontsize=12)
    plt.ylabel("Total ($)", fontsize=12)
    plt.grid(True, axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    buffer = BytesIO()
    plt.savefig(buffer, format="png", dpi=100)
    buffer.seek(0)
    imagen_png = buffer.getvalue()
    buffer.close()
    plt.close()
    return base64.b64encode(imagen_png).decode()

def generar_grafico_ventas_por_sucursal(ventas_por_sucursal):
    plt.figure(figsize=(6, 4))
    plt.pie(list(ventas_por_sucursal.values()), labels=list(ventas_por_sucursal.keys()), 
            autopct='%1.1f%%', colors=['#4CAF50', '#8BC34A', '#CDDC39'])
    plt.title("Ventas por Sucursal", fontsize=14, pad=10)
    plt.tight_layout()
    buffer = BytesIO()
    plt.savefig(buffer, format="png", dpi=100)
    buffer.seek(0)
    imagen_png = buffer.getvalue()
    buffer.close()
    plt.close()
    return base64.b64encode(imagen_png).decode()

def generar_grafico_inventario(datos_inventario):
    plt.figure(figsize=(6, 4))
    plt.pie(list(datos_inventario.values()), labels=list(datos_inventario.keys()), 
            autopct='%1.1f%%', colors=['#4CAF50', '#8BC34A', '#CDDC39'])
    plt.title("Inventario por Sucursal", fontsize=14, pad=10)
    plt.tight_layout()
    buffer = BytesIO()
    plt.savefig(buffer, format="png", dpi=100)
    buffer.seek(0)
    imagen_png = buffer.getvalue()
    buffer.close()
    plt.close()
    return base64.b64encode(imagen_png).decode()

# Aplicación principal con Flet
def principal(pagina: ft.Page):
    pagina.title = "VerdeVida - Sistema de Gestión"
    pagina.theme_mode = ft.ThemeMode.LIGHT
    pagina.bgcolor = ft.Colors.GREEN_50
    gestor_datos = DatosVerdeVida()

    def cambiar_vista(e):
        contenido_principal.controls.clear()
        indice = e.control.selected_index
        vistas = ["ventas", "clientes", "inventario", "sucursales", "estadisticas", "organigrama"]
        if 0 <= indice < len(vistas):
            vista = vistas[indice]
            try:
                if vista == "ventas":
                    contenido_principal.controls.append(vista_ventas())
                elif vista == "clientes":
                    contenido_principal.controls.append(vista_clientes())
                elif vista == "inventario":
                    contenido_principal.controls.append(vista_inventario())
                elif vista == "sucursales":
                    contenido_principal.controls.append(vista_sucursales())
                elif vista == "estadisticas":
                    contenido_principal.controls.append(vista_estadisticas())
                elif vista == "organigrama":
                    contenido_principal.controls.append(vista_organigrama())
            except Exception as ex:
                contenido_principal.controls.append(ft.Text(f"Error al cargar la vista {vista}: {str(ex)}", color=ft.Colors.RED))
        else:
            contenido_principal.controls.append(ft.Text("Vista no válida seleccionada", color=ft.Colors.RED))
        pagina.update()

    def mostrar_menu(e):
        pagina.drawer.open = True
        pagina.update()

    menu_lateral = ft.NavigationDrawer(
        controls=[
            ft.Container(height=100),
            ft.NavigationDrawerDestination(label="Ventas", icon=ft.Icons.SELL),
            ft.NavigationDrawerDestination(label="Clientes", icon=ft.Icons.PERSON),
            ft.NavigationDrawerDestination(label="Inventario", icon=ft.Icons.INVENTORY),
            ft.NavigationDrawerDestination(label="Sucursales", icon=ft.Icons.STORE),
            ft.NavigationDrawerDestination(label="Estadísticas", icon=ft.Icons.BAR_CHART),
            ft.NavigationDrawerDestination(label="Organigrama", icon=ft.Icons.BUSINESS),
        ],
        on_change=cambiar_vista,
        bgcolor=ft.Colors.GREEN_100,
    )

    def vista_ventas():
        conn = sqlite3.connect(gestor_datos.db_file)
        cursor = conn.cursor()
        cursor.execute("SELECT nombre FROM sucursales")
        sucursales = [row[0] for row in cursor.fetchall()]
        cursor.execute("SELECT id, nombre FROM clientes")
        clientes = [(row[0], row[1]) for row in cursor.fetchall()]
        conn.close()

        if not sucursales:
            return ft.Text("Error: No se encontraron sucursales en la base de datos.", color=ft.Colors.RED)

        desplegable_sucursal = ft.Dropdown(
            label="Sucursal",
            options=[ft.dropdown.Option(s) for s in sucursales],
            width=300,
            value=sucursales[0],
            label_style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD)
        )
        desplegable_cliente = ft.Dropdown(
            label="Cliente",
            options=[ft.dropdown.Option(key=c[0], text=c[1]) for c in clientes],
            width=300,
            label_style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD)
        )
        desplegable_producto = ft.Dropdown(
            label="Producto",
            width=300,
            label_style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD)
        )
        entrada_cantidad = ft.TextField(
            label="Cantidad (cajas de 25 kg)",
            keyboard_type=ft.KeyboardType.NUMBER,
            width=200,
            label_style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD)
        )
        desplegable_status = ft.Dropdown(
            label="Estado",
            options=[ft.dropdown.Option(s) for s in ["Pendiente", "Completado", "Cancelado"]],
            value="Pendiente",
            width=200,
            label_style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD)
        )
        date_picker = ft.DatePicker(
            first_date=date(2019, 1, 1),
            last_date=date.today(),
            value=date.today(),
            confirm_text="Aceptar",
            cancel_text="Cancelar",
            on_change=lambda e: actualizar_botones()
        )
        pagina.overlay.append(date_picker)
        texto_estado = ft.Text()
        boton_agregar = ft.ElevatedButton("Agregar Producto", disabled=True, bgcolor=ft.Colors.GREEN_700, color=ft.Colors.WHITE)
        boton_registrar = ft.ElevatedButton("Registrar Venta", disabled=True, bgcolor=ft.Colors.GREEN_700, color=ft.Colors.WHITE)
        lista_productos = ft.Column()
        productos_seleccionados = []

        def open_date_picker(e):
            date_picker.open = True
            pagina.update()

        def actualizar_productos(e=None):
            conn = sqlite3.connect(gestor_datos.db_file)
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT p.nombre
                FROM productos p
                JOIN sucursales s ON p.sucursal_id = s.id
                WHERE s.nombre = ?
                """,
                (desplegable_sucursal.value,)
            )
            productos = [row[0] for row in cursor.fetchall()]
            conn.close()
            desplegable_producto.options = [ft.dropdown.Option(p) for p in productos]
            desplegable_producto.value = None
            actualizar_botones()

        def actualizar_botones(e=None):
            valid_agregar = all([
                desplegable_sucursal.value,
                desplegable_producto.value,
                entrada_cantidad.value and entrada_cantidad.value.isdigit()
            ])
            valid_registrar = desplegable_sucursal.value and desplegable_cliente.value and productos_seleccionados and date_picker.value
            boton_agregar.disabled = not valid_agregar
            boton_registrar.disabled = not valid_registrar
            pagina.update()

        def agregar_producto(e):
            producto = desplegable_producto.value
            cantidad = int(entrada_cantidad.value)
            productos_seleccionados.append({"producto": producto, "cantidad": cantidad})
            lista_productos.controls.append(
                ft.Text(f"{producto}: {cantidad} cajas", color=ft.Colors.GREEN_900)
            )
            entrada_cantidad.value = ""
            desplegable_producto.value = None
            actualizar_botones()
            pagina.update()

        def registrar_venta(e):
            fecha_venta = date_picker.value.strftime("%Y-%m-%d")
            success, message = gestor_datos.agregar_venta(
                desplegable_sucursal.value,
                desplegable_cliente.value,
                productos_seleccionados,
                fecha_venta,
                desplegable_status.value
            )
            texto_estado.value = message
            if success:
                productos_seleccionados.clear()
                lista_productos.controls.clear()
                entrada_cantidad.value = ""
                desplegable_producto.value = None
                date_picker.value = date.today()
            actualizar_botones()
            pagina.update()

        desplegable_sucursal.on_change = actualizar_productos
        for control in [desplegable_sucursal, desplegable_cliente, desplegable_producto, entrada_cantidad, desplegable_status]:
            control.on_change = actualizar_botones
        boton_agregar.on_click = agregar_producto
        boton_registrar.on_click = registrar_venta
        actualizar_productos()

        return ft.Column([
            ft.Text("Registro de Ventas", size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_900),
            ft.Row([
                ft.Column([ft.Text("Sucursal:", style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD)), desplegable_sucursal], alignment=ft.MainAxisAlignment.START),
                ft.Column([ft.Text("Cliente:", style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD)), desplegable_cliente], alignment=ft.MainAxisAlignment.START)
            ], spacing=20),
            ft.Row([
                ft.Column([ft.Text("Producto:", style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD)), desplegable_producto], alignment=ft.MainAxisAlignment.START),
                ft.Column([ft.Text("Cantidad:", style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD)), entrada_cantidad], alignment=ft.MainAxisAlignment.START),
                ft.Column([ft.Text("Estado:", style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD)), desplegable_status], alignment=ft.MainAxisAlignment.START)
            ], spacing=20),
            ft.Row([
                ft.Column([ft.Text("Fecha de Venta:", style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD)), 
                          ft.ElevatedButton("Seleccionar Fecha", on_click=open_date_picker, bgcolor=ft.Colors.BLUE_800, color=ft.Colors.WHITE)], 
                         alignment=ft.MainAxisAlignment.START)
            ], spacing=20),
            ft.Row([boton_agregar, boton_registrar], spacing=20),
            ft.Column([ft.Text("Productos Seleccionados:", style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD)), lista_productos]),
            texto_estado
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)

    def vista_clientes():
        entrada_nombre = ft.TextField(label="Nombre", width=300, label_style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD))
        entrada_correo = ft.TextField(label="Correo", width=300, label_style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD))
        desplegable_genero = ft.Dropdown(
            label="Género",
            options=[ft.dropdown.Option(g) for g in ["Masculino", "Femenino", "Otro"]],
            width=200,
            label_style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD)
        )
        entrada_telefono = ft.TextField(label="Teléfono", width=200, label_style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD))
        entrada_direccion = ft.TextField(label="Dirección", width=400, label_style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD))
        texto_estado = ft.Text()
        boton_registrar = ft.ElevatedButton("Registrar Cliente", disabled=True, bgcolor=ft.Colors.GREEN_700, color=ft.Colors.WHITE)
        lista_clientes = ft.Column()

        def actualizar_lista_clientes():
            conn = sqlite3.connect(gestor_datos.db_file)
            cursor = conn.cursor()
            cursor.execute("SELECT nombre, correo, genero, telefono, direccion FROM clientes")
            lista_clientes.controls.clear()
            for cliente in cursor.fetchall():
                lista_clientes.controls.append(
                    ft.Text(f"{cliente[0]} - {cliente[1]} - {cliente[2]} - {cliente[3]} - {cliente[4]}", color=ft.Colors.GREEN_900)
                )
            conn.close()
            pagina.update()

        def actualizar_boton(e=None):
            valid = all([
                entrada_nombre.value,
                entrada_correo.value,
                desplegable_genero.value,
                entrada_telefono.value,
                entrada_direccion.value
            ])
            boton_registrar.disabled = not valid
            pagina.update()

        def registrar_cliente(e):
            cliente_id = gestor_datos.agregar_cliente(
                entrada_nombre.value,
                entrada_correo.value,
                desplegable_genero.value,
                entrada_telefono.value,
                entrada_direccion.value
            )
            if cliente_id:
                texto_estado.value = f"Cliente registrado con ID: {cliente_id}"
                entrada_nombre.value = ""
                entrada_correo.value = ""
                desplegable_genero.value = None
                entrada_telefono.value = ""
                entrada_direccion.value = ""
                actualizar_lista_clientes()
                actualizar_boton()
            else:
                texto_estado.value = "Error al registrar cliente"
            pagina.update()

        for control in [entrada_nombre, entrada_correo, desplegable_genero, entrada_telefono, entrada_direccion]:
            control.on_change = actualizar_boton
        boton_registrar.on_click = registrar_cliente
        actualizar_lista_clientes()

        return ft.Column([
            ft.Text("Gestión de Clientes", size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_900),
            ft.Row([entrada_nombre, entrada_correo], spacing=10),
            ft.Row([desplegable_genero, entrada_telefono], spacing=10),
            entrada_direccion,
            boton_registrar,
            texto_estado,
            ft.Text("Lista de Clientes", size=16, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_900),
            lista_clientes
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)

    def vista_inventario():
        conn = sqlite3.connect(gestor_datos.db_file)
        cursor = conn.cursor()
        cursor.execute("SELECT id, nombre FROM sucursales")
        sucursales = cursor.fetchall()
        conn.close()
        if not sucursales:
            return ft.Text("Error: No se encontraron sucursales en la base de datos.", color=ft.Colors.RED)

        tabs = []
        for sucursal in sucursales:
            sucursal_id, nombre = sucursal
            conn = sqlite3.connect(gestor_datos.db_file)
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT nombre, precio, stock, categoria
                FROM productos
                WHERE sucursal_id = ?
                """,
                (sucursal_id,)
            )
            productos = cursor.fetchall()
            conn.close()
            tabs.append(
                ft.Tab(
                    text=nombre,
                    content=ft.Column([
                        ft.Text(f"{p[0]} ({p[3]}): ${p[1]} - Stock: {p[2]} cajas", size=16, color=ft.Colors.GREEN_900)
                        for p in productos
                    ])
                )
            )
        pestañas_inventario = ft.Tabs(selected_index=0, tabs=tabs)
        return ft.Column([
            ft.Text("Inventario por Sucursal", size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_900),
            pestañas_inventario
        ], alignment=ft.MainAxisAlignment.CENTER)

    def vista_estadisticas():
        conn = sqlite3.connect(gestor_datos.db_file)
        cursor = conn.cursor()
        cursor.execute("SELECT nombre FROM sucursales")
        sucursales = [row[0] for row in cursor.fetchall()]
        conn.close()
        if not sucursales:
            return ft.Text("Error: No se encontraron sucursales en la base de datos.", color=ft.Colors.RED)

        desplegable_sucursal = ft.Dropdown(
            label="Filtrar por Sucursal",
            options=[ft.dropdown.Option("Todas")] + [ft.dropdown.Option(s) for s in sucursales],
            value="Todas",
            width=300,
            label_style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD)
        )
        date_picker_inicio = ft.DatePicker(
            first_date=date(2019, 1, 1),
            last_date=date.today(),
            value=date(2019, 1, 1),
            confirm_text="Aceptar",
            cancel_text="Cancelar",
            on_change=lambda e: actualizar_graficos()
        )
        date_picker_fin = ft.DatePicker(
            first_date=date(2019, 1, 1),
            last_date=date.today(),
            value=date.today(),
            confirm_text="Aceptar",
            cancel_text="Cancelar",
            on_change=lambda e: actualizar_graficos()
        )
        pagina.overlay.extend([date_picker_inicio, date_picker_fin])
        contenedor_graficos = ft.Column()
        texto_error = ft.Text()

        def open_date_picker_inicio(e):
            date_picker_inicio.open = True
            pagina.update()

        def open_date_picker_fin(e):
            date_picker_fin.open = True
            pagina.update()

        def actualizar_graficos(e=None):
            contenedor_graficos.controls.clear()
            texto_error.value = ""
            sucursal = None if desplegable_sucursal.value == "Todas" else desplegable_sucursal.value
            fecha_inicio = date_picker_inicio.value
            fecha_fin = date_picker_fin.value

            if fecha_inicio and fecha_fin and fecha_fin < fecha_inicio:
                texto_error.value = "La fecha final debe ser mayor o igual a la fecha inicial"
                contenedor_graficos.controls.append(texto_error)
                pagina.update()
                return

            try:
                ventas = gestor_datos.obtener_ventas_por_fecha(sucursal, fecha_inicio, fecha_fin)
                ventas_por_genero = gestor_datos.obtener_ventas_por_genero(sucursal, fecha_inicio, fecha_fin)
                ventas_por_sucursal = gestor_datos.obtener_ventas_por_sucursal(fecha_inicio, fecha_fin)
                datos_inventario = gestor_datos.obtener_inventario_por_sucursal()

                if not ventas:
                    texto_error.value = "No se encontraron ventas para el rango de fechas seleccionado."
                    contenedor_graficos.controls.append(texto_error)
                else:
                    contenedor_graficos.controls.append(ft.Text("Ventas por Fecha", size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_900))
                    grafico = generar_grafico_ventas_por_fecha(ventas)
                    if grafico:
                        contenedor_graficos.controls.append(ft.Image(src_base64=grafico, width=600, height=300))
                    else:
                        contenedor_graficos.controls.append(ft.Text("No hay datos suficientes para el gráfico de ventas por fecha.", size=14, color=ft.Colors.GREY_600))

                if any(ventas_por_genero.values()):
                    contenedor_graficos.controls.append(ft.Text("Ventas por Género", size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_900))
                    contenedor_graficos.controls.append(ft.Image(src_base64=generar_grafico_ventas_por_genero(ventas_por_genero), width=500, height=300))
                else:
                    contenedor_graficos.controls.append(ft.Text("No hay datos de ventas por género.", size=14, color=ft.Colors.GREY_600))

                if any(ventas_por_sucursal.values()):
                    contenedor_graficos.controls.append(ft.Text("Ventas por Sucursal", size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_900))
                    contenedor_graficos.controls.append(ft.Image(src_base64=generar_grafico_ventas_por_sucursal(ventas_por_sucursal), width=400, height=300))
                else:
                    contenedor_graficos.controls.append(ft.Text("No hay datos de ventas por sucursal.", size=14, color=ft.Colors.GREY_600))

                if datos_inventario and sum(datos_inventario.values()) > 0:
                    contenedor_graficos.controls.append(ft.Text("Inventario por Sucursal", size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_900))
                    contenedor_graficos.controls.append(ft.Image(src_base64=generar_grafico_inventario(datos_inventario), width=400, height=300))
                else:
                    contenedor_graficos.controls.append(ft.Text("No hay datos de inventario.", size=14, color=ft.Colors.GREY_600))

            except Exception as ex:
                texto_error.value = f"Error al generar estadísticas: {str(ex)}"
                contenedor_graficos.controls.append(texto_error)

            pagina.update()

        for control in [desplegable_sucursal]:
            control.on_change = actualizar_graficos
        actualizar_graficos()

        return ft.Column([
            ft.Text("Estadísticas", size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_900),
            ft.Row([
                ft.Column([ft.Text("Sucursal:", style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD)), desplegable_sucursal], alignment=ft.MainAxisAlignment.START),
                ft.Column([ft.Text("Fecha de Inicio:", style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD)), 
                          ft.ElevatedButton("Seleccionar Fecha", on_click=open_date_picker_inicio, bgcolor=ft.Colors.BLUE_800, color=ft.Colors.WHITE)], 
                         alignment=ft.MainAxisAlignment.START),
                ft.Column([ft.Text("Fecha de Fin:", style=ft.TextStyle(color=ft.Colors.GREEN_900, weight=ft.FontWeight.BOLD)), 
                          ft.ElevatedButton("Seleccionar Fecha", on_click=open_date_picker_fin, bgcolor=ft.Colors.BLUE_800, color=ft.Colors.WHITE)], 
                         alignment=ft.MainAxisAlignment.START)
            ], spacing=20),
            contenedor_graficos
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)

    def vista_organigrama():
        conn = sqlite3.connect(gestor_datos.db_file)
        cursor = conn.cursor()
        cursor.execute("SELECT nombre, rol, sucursal_id FROM empleados")
        empleados = cursor.fetchall()
        conn.close()

        organigrama = ft.Column([
            ft.Container(
                content=ft.Text("Directora General: Ana López", size=16, text_align=ft.TextAlign.CENTER, color=ft.Colors.GREEN_900),
                bgcolor=ft.Colors.GREEN_100,
                padding=10,
                border=ft.border.all(1, ft.Colors.BLACK),
                width=150,
                alignment=ft.alignment.center
            ),
            ft.Row([
                ft.Container(
                    content=ft.Text("Gerente de Ventas: Juan Pérez", size=14, text_align=ft.TextAlign.CENTER, color=ft.Colors.GREEN_900),
                    bgcolor=ft.Colors.GREEN_50,
                    padding=10,
                    border=ft.border.all(1, ft.Colors.BLACK),
                    width=120,
                    alignment=ft.alignment.center
                ),
                ft.Container(
                    content=ft.Text("Gerente de Inventario: María Gómez", size=14, text_align=ft.TextAlign.CENTER, color=ft.Colors.GREEN_900),
                    bgcolor=ft.Colors.GREEN_50,
                    padding=10,
                    border=ft.border.all(1, ft.Colors.BLACK),
                    width=120,
                    alignment=ft.alignment.center
                )
            ], alignment=ft.MainAxisAlignment.CENTER, spacing=20),
            ft.Row([
                ft.Container(
                    content=ft.Text("Vendedor: Luis Martínez\n(Suc. Centro)", size=12, text_align=ft.TextAlign.CENTER, color=ft.Colors.GREEN_900),
                    bgcolor=ft.Colors.GREEN_50,
                    padding=10,
                    border=ft.border.all(1, ft.Colors.BLACK),
                    width=100,
                    alignment=ft.alignment.center
                ),
                ft.Container(
                    content=ft.Text("Vendedora: Carla Ruiz\n(Suc. Norte)", size=12, text_align=ft.TextAlign.CENTER, color=ft.Colors.GREEN_900),
                    bgcolor=ft.Colors.GREEN_50,
                    padding=10,
                    border=ft.border.all(1, ft.Colors.BLACK),
                    width=100,
                    alignment=ft.alignment.center
                ),
                ft.Container(
                    content=ft.Text("Logística: Pedro Sánchez\n(Suc. Sur)", size=12, text_align=ft.TextAlign.CENTER, color=ft.Colors.GREEN_900),
                    bgcolor=ft.Colors.GREEN_50,
                    padding=10,
                    border=ft.border.all(1, ft.Colors.BLACK),
                    width=100,
                    alignment=ft.alignment.center
                )
            ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=20)

        return ft.Column([
            ft.Text("Organigrama Empresarial", size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_900),
            organigrama
        ], alignment=ft.MainAxisAlignment.CENTER)

    def vista_sucursales():
        conn = sqlite3.connect(gestor_datos.db_file)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT s.nombre, COUNT(v.id), SUM(p.stock)
            FROM sucursales s
            LEFT JOIN ventas v ON v.sucursal_id = s.id
            LEFT JOIN productos p ON p.sucursal_id = s.id
            GROUP BY s.nombre
        """)
        sucursales = cursor.fetchall()
        conn.close()
        if not sucursales:
            return ft.Text("Error: No se encontraron sucursales en la base de datos.", color=ft.Colors.RED)

        lista_sucursales = ft.Column([
            ft.Text(f"{s[0]}: {s[1]} ventas, {s[2] or 0} cajas en stock", size=16, color=ft.Colors.GREEN_900)
            for s in sucursales
        ])
        return ft.Column([
            ft.Text("Sucursales", size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_900),
            lista_sucursales
        ], alignment=ft.MainAxisAlignment.CENTER)

    pagina.drawer = menu_lateral
    barra_superior = ft.AppBar(
        title=ft.Text("VerdeVida", size=30, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_900),
        leading=ft.IconButton(icon=ft.Icons.MENU, on_click=mostrar_menu),
        bgcolor=ft.Colors.WHITE
    )

    contenido_principal = ft.Column()
    contenedor_scroll = ft.Column(
        controls=[contenido_principal],
        expand=True,
        scroll=ft.ScrollMode.AUTO
    )

    pie_pagina = ft.Container(
        content=ft.Text("VerdeVida © 2025 - Sistema de Gestión de Frutas y Verduras", size=12, color=ft.Colors.GREY_600),
        alignment=ft.alignment.center,
        padding=10,
        bgcolor=ft.Colors.GREEN_50
    )

    pagina.add(barra_superior, contenedor_scroll, pie_pagina)
    contenido_principal.controls.append(vista_ventas())
    pagina.update()

if __name__ == "__main__":
    # La aplicación se abrirá en un puerto local y se ejecutará en tu navegador web.
    ft.app(target=principal, view=ft.AppView.WEB_BROWSER)