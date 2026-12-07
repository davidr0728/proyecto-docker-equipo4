# Mesa de ayuda: incidencias técnicas con Docker

> Proyecto final de **Sistemas Operativos**, Equipo 4, Tema 5.
> Una pequeña mesa de ayuda para reportar fallas de equipos del laboratorio, corriendo en contenedores sobre Ubuntu Server 24.04.

![Interfaz de la mesa de ayuda](docs/interfaz.png)

Cada falla se registra con equipo afectado, descripción y estado. El número de ticket (`TCK-001`, `TCK-002`...) lo asigna el sistema. Los tres LEDs de arriba cuentan cuántas fallas están abiertas, en proceso o resueltas.

## Cómo está armado

![Arquitecxtura del sistema](docs/arquitectura.png)

| Pieza | Qué es | Para qué sirve |
|---|---|---|
| `web` | Contenedor Python + Flask | Muestra la página y habla con la base de datos |
| `db` | Contenedor MariaDB 11.4 | Guarda las incidencias |
| `red_interna` | Red bridge | Solo `web` puede llegar a `db`; el puerto 3306 no sale al exterior |
| `db_data` | Volumen nombrado | Los datos sobreviven aunque se destruyan los contenedores |

## Estructura del repositorio

```
proyecto-docker-equipo4/
├── app/
│   ├── app.py              # lógica: rutas y acceso a la base de datos
│   ├── templates/          # la página (HTML con Jinja)
│   ├── static/             # estilos (CSS)
│   └── requirements.txt
├── db/init.sql             # crea la tabla en el primer arranque
├── docs/                   # capturas e informe
├── Dockerfile              # imagen de la aplicación web
├── compose.yaml            # servicios, red y volumen
├── .env.example            # plantilla de variables (sin claves reales)
└── README.md
```

## Para levantarlo

Necesitas Ubuntu Server 24.04 con Docker Engine y el plugin de Compose, y tu usuario en el grupo `docker`.

```bash
cp .env.example .env      # abre .env y pon tus propias claves
docker compose build
docker compose up -d
```

Abre `http://IP-DE-LA-VM:8080` en el navegador (la IP sale con `hostname -I`).

Para apagarlo: `docker compose down`. **Nunca uses `down -v`** si quieres conservar los datos, porque `-v` borra el volumen.

## Qué probamos

| # | Prueba | Qué demuestra |
|---|---|---|
| 1 | `docker compose build`, `docker images` | La imagen se construye y queda identificada |
| 2 | `up -d`, `ps`, `logs`, `network ls`, `volume ls` | Los servicios arrancan y comparten red y volumen |
| 3 | Registrar fallas en el navegador | La app guarda y lista datos de punta a punta |
| 4 | `down` sin `-v` y `up -d` | Los datos persisten aunque el contenedor se destruya |
| 5 | Ocupar el puerto 8080 y diagnosticar | Se identifica y corrige un fallo real con `ps -a`, `ss -tulpn` y `logs` |

## Seguridad

- Las claves viven solo en `.env`, que está en `.gitignore`. En el repositorio solo hay `.env.example`.
- Solo se publica el puerto `8080`. La base de datos no es accesible desde fuera de la red interna.
- Las consultas SQL usan parámetros (`%s`), lo que evita la inyección SQL.

## Equipo

| Integrante | Responsabilidad |
|---|---|
| David Ramos | Docker Compose y base de datos |
| Roberto Quintero | Pruebas y documentación |
| Osvaldo Solís | Aplicación web e imagen Docker |
| Luis Cortéz | Infraestructura |

Universidad Tecnológica de Panamá, Sistemas Operativos, diciembre de 2026.

## Resultados de las pruebas

### Prueba 3: Registro de incidencias

Se registraron dos incidencias: TCK-001 (PC-LAB-01, sin Internet, Abierto) y TCK-002 (PC-LAB-02, fallo de teclado, Resuelto). Ambos registros se almacenaron y visualizaron correctamente.

### Prueba 4: Persistencia de datos

Se eliminaron y recrearon los contenedores sin borrar el volumen db_data. El identificador del contenedor web cambio de 563ef72e4f6e a fdd4f6cd8d52. Ambas incidencias conservaron sus datos y estados originales. Resultado satisfactorio.

### Verificacion de seguridad

El archivo .env esta excluido mediante .gitignore y no aparece en el historial de Git consultado. El puerto 3306 de MariaDB no esta publicado hacia el host.

## Evidencias de las pruebas

- [Prueba 1: Construcción de la imagen](docs/01_construccion_imagen.png)
- [Prueba 2: Contenedores activos](docs/02_contenedores_activos.png)
- [Prueba 3: Registro de incidencias](docs/03_registro_incidencias.png)
- [Prueba 4: Eliminación de contenedores](docs/04_eliminacion_contenedores.png)
- [Prueba 4: Recreación de contenedores](docs/05_recreacion_contenedores.png)
- [Prueba 4: Persistencia verificada](docs/06_persistencia_verificada.png)
- [Verificación de seguridad](docs/07_verificacion_seguridad.png)

## Informe técnico

[Descargar informe técnico del Equipo 4 (PDF)](docs/Informe_Tecnico_Equipo_4.pdf)
