# Incidencias técnicas con Docker (Equipo 4, Tema 5)

Aplicación web (Flask) para **registrar y consultar incidencias técnicas**, conectada a **MariaDB**.
Se despliega con Docker Compose en Ubuntu Server 24.04. Los datos persisten en un volumen nombrado.

Campos de cada incidencia: número de ticket, equipo afectado, descripción del fallo y estado.

## Estructura

```
proyecto-docker-equipo4/
├── app/                # app.py y requirements.txt
├── db/init.sql         # crea la tabla en el primer arranque
├── Dockerfile          # imagen de la aplicación web
├── compose.yaml        # servicios web y db, red interna y volumen
├── .env.example        # plantilla de variables (sin credenciales reales)
└── README.md
```

## Requisitos

- Ubuntu Server 24.04 con Docker Engine y el plugin `docker-compose-plugin` (repositorio oficial de Docker, no snap).
- Usuario en el grupo `docker` (`sudo usermod -aG docker $USER`, luego cerrar y abrir sesión).

## Levantar el sistema

```bash
cp .env.example .env        # editar .env y poner claves propias
docker compose build
docker compose up -d
```

Abrir en el navegador del equipo anfitrión: `http://<IP-DE-LA-VM>:8080`
(la IP se obtiene con `ip -4 a` o `hostname -I`).

## Verificar

```bash
docker compose ps
docker compose logs
docker network ls
docker volume ls
```

## Detener

```bash
docker compose down         # conserva los datos
```

> **Nunca usar `docker compose down -v`** si se quieren conservar los datos: `-v` borra el volumen.

## Pruebas realizadas

| # | Prueba | Comandos principales |
|---|--------|----------------------|
| 1 | Construcción e identificación de la imagen | `docker compose build`, `docker images` |
| 2 | Ciclo de vida y registros | `docker compose up -d`, `ps`, `logs`, `docker network ls`, `docker volume ls` |
| 3 | Operación funcional end-to-end | Registrar 2 incidencias en el navegador y comprobar que se listan |
| 4 | Persistencia ante destrucción del contenedor | `docker compose down` (sin `-v`), `docker compose up -d`, recargar el navegador |
| 5 | Simulación de fallo y diagnóstico | Ver informe PDF (`logs`, `ps`, `ss -tulpn`) |

## Seguridad

- Credenciales solo en `.env` (excluido del repositorio con `.gitignore`).
- Solo se publica el puerto `8080`. El `3306` de MariaDB **no** se publica: la BD es accesible únicamente desde la red interna `red_interna`.
