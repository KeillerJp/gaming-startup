from flask import Flask, render_template, request, redirect, url_for, session, g
from datetime import datetime
import sqlite3

app = Flask(__name__)
app.secret_key = "clave_secreta"  # Necesario para manejar sesiones
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE_DIR, "database.db")

# Diccionario de usuarios (ejemplo)
USUARIOS = {
    "edwin": "1234",
    "sena": "5678"
}

imagenes = [
    "https://upload.wikimedia.org/wikipedia/en/1/1f/Dead_cells_cover_art.png",
    "https://cdn.hobbyconsolas.com/sites/navi.axelspringer.es/public/media/image/2018/06/hollow-knight.jpg?tf=1200x900",
    "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSsRo2xEUEZMHAgq2tI7BMELsUiEIssf8FzQw&s"
]

def init_database ():
    with sqlite3.connect(DB) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                email TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.commit()
        print("✅ Conexión exitosa...🚀🚀👌")

# ✅ 1. Conexión a la base de datos
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()

# ✅ 2. Inicializar la base de datos
@app.route('/init')
def init_db():
    db = get_db()
    # 👇 Corregido: "IF NOT EXITS" → "IF NOT EXISTS"
    db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            password TEXT NOT NULL
        )
    """)
    db.commit()
    return "Base de datos inicializada ✅"

# ✅ 3. Ruta de login
@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        usuario = request.form.get("username")
        clave = request.form.get("password")

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE username = ? AND password = ?",
            (usuario, clave)
        ).fetchone()

        if user:
            session["usuario"] = usuario
            return redirect(url_for("principal"))
        else:
            error = "Usuario o contraseña incorrectos"

    return render_template("login.html", error=error)

@app.route("/registrar", methods=["GET", "POST"])
def registrar():
    error = None
    message = None

    if request.method == "POST":
        usuario = request.form.get("username")
        clave = request.form.get("password")

        db = get_db()
        existing = db.execute(
            "SELECT * FROM users WHERE username = ?", (usuario,)
        ).fetchone()

        if existing:
            error = "El usuario ya existe"
        else:
            db.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (usuario, clave)
            )
            print(usuario, clave )
            db.commit()
            message = "Usuario registrado correctamente ✅"
            return redirect(url_for("login"))

    return render_template("registrar.html", error=error, message=message)

@app.route("/juegos", methods=["GET", "POST"])
def juegos():
    if "usuario" not in session:
        return redirect(url_for("login"))

    resultado = None
    error = None

    if request.method == "POST":
        num1 = request.form.get("num1", "").strip()
        num2 = request.form.get("num2", "").strip()

        if not num1 or not num2:
            error = "Completa ambos campos."
        else:
            num1 = num1.replace(",", ".")
            num2 = num2.replace(",", ".")
            try:
                n1 = float(num1)
                n2 = float(num2)
                resultado = n1 * n2
            except ValueError:
                error = "Ingrese solo números válidos."

    return render_template(
        "juegos.html",
        resultado=resultado,
        error=error,
        imagenes=imagenes,
        usuario=session["usuario"]
    )

# ✅ 5. Página principal
@app.route("/principal")
def principal():
    if "usuario" not in session:
        return redirect(url_for("login"))

    current_date = datetime.now()
    juegos = [
        {"nombre": "Dead Cells", "precio": ["$20.000"], "img": "https://upload.wikimedia.org/wikipedia/en/1/1f/Dead_cells_cover_art.png"},
        {"nombre": "Hollow Knight", "precio": ["$22.000"], "img": "https://cdn.hobbyconsolas.com/sites/navi.axelspringer.es/public/media/image/2018/06/hollow-knight.jpg?tf=1200x900"},
        {"nombre": "Clash Royale", "precio": ["Recargas: $10.000 - $100.000"], "img": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSsRo2xEUEZMHAgq2tI7BMELsUiEIssf8FzQw&s"},
        {"nombre": "DB Legends", "precio": ["Recargas: $15.000 - $100.000"], "img": "https://play-lh.googleusercontent.com/TNLEWYQuWBcAMT2gS0HqSm2XVMNhbA2DyRI5WP8qgonoQH22r5u6w50ZHvXIkZDvdw"},
        {"nombre": "Minecraft", "precio": ["Precio: $10.000", "Recargas: $10.000 - $50.000"], "img": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQBw9g6jfRMqOerLIjz4rhmQK5-V3D19bbjdw&s"},
        {"nombre": "Call of Duty", "precio": ["$25.000"], "img": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRsDe4Ai9vs58OpQfqqiV06zgU0tHSkdkQuoA&s"}
    ]

    return render_template(
        "index.html",
        name=session["usuario"],
        juegos=juegos,
        current_date=current_date
    )

# ✅ 6. Otras rutas
@app.route("/acerca")
def acerca():
    if "usuario" not in session:
        return redirect(url_for("login"))
    return render_template("acerca.html")

@app.route("/logout")
def logout():
    session.pop("usuario", None)
    return redirect(url_for("login"))

@app.route("/elotro")
def elotro():
    if "usuario" not in session:
        return redirect(url_for("login"))
    current_date = datetime.now()
    amigos = ["Carlos", "María", "Pedro", "Ana"]
    return render_template("elotro.html", name=session["usuario"], amigos=amigos, current_date=current_date)

@app.route("/base")
def base():
    if "usuario" not in session:
        return redirect(url_for("login"))
    return render_template("base.html")

if __name__ == "__main__":
    init_database()
    app.run(debug=True, port=5001)
