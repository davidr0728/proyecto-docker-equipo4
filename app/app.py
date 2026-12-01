"""Registro de incidencias técnicas (Equipo 4, Tema 5).

App mínima en Flask con dos operaciones sobre MariaDB:
  - CREAR  una incidencia (formulario)
  - CONSULTAR (listar) las incidencias guardadas
"""
import os
import time

import pymysql
from flask import Flask, redirect, render_template_string, request, url_for

app = Flask(__name__)

# La configuración llega por variables de entorno (las inyecta compose.yaml
# desde el archivo .env). Si falta alguna, falla con KeyError: así se nota rápido.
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
    """Abre una conexión a MariaDB, reintentando si la BD aún está arrancando."""
    ultimo_error = None
    for n in range(1, intentos + 1):
        try:
            return pymysql.connect(**DB_CONFIG)
        except pymysql.err.OperationalError as error:
            ultimo_error = error
            print(f"[app] BD no disponible (intento {n}/{intentos}): {error}", flush=True)
            time.sleep(espera)
    raise ultimo_error


PAGINA = """
<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <title>Incidencias técnicas</title>
  <style>
    body { font-family: sans-serif; max-width: 820px; margin: 2rem auto; padding: 0 1rem; }
    form { display: grid; gap: .6rem; margin-bottom: 2rem; }
    input, select, textarea, button { padding: .5rem; font-size: 1rem; }
    table { border-collapse: collapse; width: 100%; }
    th, td { border: 1px solid #ccc; padding: .4rem .6rem; text-align: left; }
    th { background: #eee; }
    .error { color: #b00020; }
  </style>
</head>
<body>
  <h1>Incidencias técnicas</h1>

  {% if error %}<p class="error">{{ error }}</p>{% endif %}

  <h2>Registrar incidencia</h2>
  <form method="post" action="{{ url_for('crear') }}">
    <input name="ticket" placeholder="Número de ticket (ej. TCK-001)" required maxlength="20">
    <input name="equipo_afectado" placeholder="Equipo afectado" required maxlength="100">
    <textarea name="descripcion" placeholder="Descripción del fallo" required rows="3"></textarea>
    <select name="estado">
      {% for e in estados %}<option>{{ e }}</option>{% endfor %}
    </select>
    <button type="submit">Guardar</button>
  </form>

  <h2>Incidencias registradas ({{ incidencias|length }})</h2>
  <table>
    <tr><th>Ticket</th><th>Equipo afectado</th><th>Descripción</th><th>Estado</th></tr>
    {% for i in incidencias %}
    <tr>
      <td>{{ i.ticket }}</td><td>{{ i.equipo_afectado }}</td>
      <td>{{ i.descripcion }}</td><td>{{ i.estado }}</td>
    </tr>
    {% else %}
    <tr><td colspan="4">Aún no hay incidencias.</td></tr>
    {% endfor %}
  </table>
</body>
</html>
"""


def listar():
    """CONSULTAR: devuelve todas las incidencias, la más reciente primero."""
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
    return render_template_string(
        PAGINA,
        incidencias=listar(),
        estados=ESTADOS,
        error=request.args.get("error"),
    )


@app.route("/crear", methods=["POST"])
def crear():
    """CREAR: inserta una incidencia. Usa parámetros (%s) para evitar inyección SQL."""
    ticket = request.form["ticket"].strip()
    equipo = request.form["equipo_afectado"].strip()
    descripcion = request.form["descripcion"].strip()
    estado = request.form.get("estado", "Abierto")
    if estado not in ESTADOS:
        estado = "Abierto"

    conexion = get_connection()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "INSERT INTO incidencias (ticket, equipo_afectado, descripcion, estado) "
                "VALUES (%s, %s, %s, %s)",
                (ticket, equipo, descripcion, estado),
            )
    except pymysql.err.IntegrityError:
        return redirect(url_for("inicio", error=f"El ticket {ticket} ya existe."))
    finally:
        conexion.close()
    return redirect(url_for("inicio"))


if __name__ == "__main__":
    # 0.0.0.0 para que sea accesible desde fuera del contenedor.
    app.run(host="0.0.0.0", port=5000)
