# Imagen base: Python ligero (variante "slim"). Trae el intérprete y pip.
FROM python:3.12-slim

# Para que los print() salgan al instante en "docker compose logs"
ENV PYTHONUNBUFFERED=1

# Carpeta de trabajo dentro del contenedor. Las rutas siguientes son relativas a ella.
WORKDIR /app

# Se copia primero solo requirements.txt: si el código cambia pero las
# dependencias no, Docker reutiliza la capa de pip install (build más rápido).
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Ahora sí, el código de la aplicación.
COPY app/ .

# Documenta que la app escucha en el 5000 (no publica nada por sí solo).
EXPOSE 5000

# Comando que se ejecuta al iniciar el contenedor.
CMD ["python", "app.py"]
