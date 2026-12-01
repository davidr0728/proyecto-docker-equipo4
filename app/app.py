"""Mesa de ayuda: Registro de incidencias tecnicas (Equipo 4, Tema 5).

App minima en Flask con dos operaciones sobre MariaDB:
  - CREAR  una incidencia (formulario)
  - CONSULTAR (listar) las incidencias guardadas
  El aspecto de la pagina vive en templates/index.html y static/estilo.css.
"""
import os
import socket
import time
import uuid

import pymysql
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

# La configuracion llega por variables de entorno (las inyecta compose.yaml
# desde el archivo .env). Si falta alguna, falla con KeyError: asi se nota rapido.
DB_CONFIG = {
    "host": os.environ["DB_HOST"],  # nombre del servicio en compose ("db"), NO localhost
    "port": int(os.environ.get("DB_PORT", "3306")),
    "user": os.environ["DB_USER"],
    "password": os.environ["DB_PASSWORD"],
    "database": os.environ["DB_NAME"],
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": True,
}

ESTADOS = ["Abierto", "En proceso", "Resuelto"]


def get_connection(intentos=10, espera=3):
    """Abre una conexion a MariaDB, reintentando si la BD aun esta arrancando."""
    ultimo_error = None
    for n in range(1, intentos + 1):
        try:
            return pymysql.connect(**DB_CONFIG)
        except pymysql.err.OperationalError as error:
            ultimo_error = error
            print(f"[app] BD no disponible (intento {n}/{intentos}): {error}", flush=True)
            time.sleep(espera)
    raise ultimo_error


def listar():
    """CONSULTAR: devuelve todas las incidencias, la mas reciente primero."""
    conexion = get_connection()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT ticket, equipo_afectado, descripcion, estado "
                "FROM incidencias ORDER BY id DESC"
            )
            return cursor.fetchall()
    finally:
        conexion.close()


@app.route("/")
def inicio():
    incidencias = listar()

    #Cuantas incidencias hay en cada estado (alimenta los LEDs de la cabecera).
    conteo = {estado : 0 for estado in ESTADOS}
    for fila in incidencias:
        conteo[fila["estado"]] = conteo.get(fila["estado"], 0) + 1

    return render_template(
       "index.html",
        incidencias = incidencias,
        estados = ESTADOS,
        conteo = conteo,
        #Dentro de un contenedor, el hostname es el ID corto del contenedor.
        #Cambia cada vez que el contenedor se recrea;los datos no.
        contenedor = socket.gethostname(),
        error = request.args.get("error"),
        registrada = request.args.get("ok"),
        )


@app.route("/crear", methods =["POST"])
def crear():
    """CREAR: inserta una incidencia. El número de ticket lo genera la app.

    Se inserta con un ticket provisional y enseguida se reemplaza por TCK-<id>,
    donde id es el AUTO_INCREMENT de MariaDB. Así los tickets siguen el orden
    de creación (TCK-001, TCK-002...) sin cambiar la tabla ni perder datos.
    Usa parámetros (%s) para evitar inyección SQL.
    """
    equipo = request.form["equipo_afectado"].strip()
    descripcion = request.form["descripcion"].strip()
    estado = request.form.get("estado", "Abierto")
    if estado not in ESTADOS:
        estado = "Abierto"

    provisional = "PEND-" + uuid.uuid4().hex[:12]
    conexion = get_connection()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "INSERT INTO incidencias (ticket, equipo_afectado, descripcion, estado)"
                "VALUES (%s, %s, %s, %s)",
                (provisional, equipo, descripcion, estado),
            )
            nuevo_id = cursor.lastrowid
            ticket = f"TCK-{nuevo_id:03d}"
            cursor.execute(
                "UPDATE incidencias SET ticket = %s WHERE id = %s", (ticket, nuevo_id)
            )
    finally:
        conexion.close()
    return redirect(url_for("inicio", ok = ticket))

if __name__ == "__main__":
    #0.0.0.0 para que sea accesible desde fuera del contenedor.
    app.run(host = "0.0.0.0", port = 5000)