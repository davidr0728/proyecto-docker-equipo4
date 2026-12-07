# Mesa de ayuda: incidencias técnicas con Docker

> Proyecto final de **Sistemas Operativos**, Equipo 4, Tema 5.
> Una pequeña mesa de ayuda para reportar fallas de equipos del laboratorio, corriendo en contenedores sobre Ubuntu Server 24.04.

![Interfaz de la mesa de ayuda](docs/interfaz.png)

Cada falla se registra con equipo afectado, descripción y estado. El número de ticket (`TCK-001`, `TCK-002`...) lo asigna el sistema. Los tres LEDs de arriba cuentan cuántas fallas están abiertas, en proceso o resueltas.

## Cómo está armado

![Arquitectura del sistema](docs/arquitectura.png)

| Pieza | Qué es | Para qué sirve |
|---|---|---|
| `web` | Contenedor Python + Flask | Muestra la página y habla con la base de datos |
| `db` | Contenedor MariaDB 11.4 | Guarda las incidencias |
| `red_interna` | Red bridge | Permite la comunicación entre `web` y `db` sin publicar el puerto 3306 |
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
| 2 | `up -d`, `ps`, `logs`, `network ls`, `volume ls` | Los servicios arrancan, comparten red y MariaDB utiliza un volumen persistente |
| 3 | Registrar fallas en el navegador | La app guarda y lista datos de punta a punta |
| 4 | `down` sin `-v` y `up -d` | Los datos persisten aunque el contenedor se destruya |
| 5 | Conflicto del puerto 8080 y caída controlada de MariaDB | Se identifica y corrige un fallo real con `ps -a`, `ss -tulpn` y `logs` |

## Seguridad

- Las claves viven solo en `.env`, que está en `.gitignore`. En el repositorio solo hay `.env.example`.
- Solo se publica el puerto `8080`. El puerto 3306 de MariaDB no se publica hacia el host.
- Las consultas SQL usan parámetros (`%s`), lo que ayuda a prevenir la inyección SQL.

## Equipo

| Integrante | Responsabilidad |
|---|---|
| David Ramos | Docker Compose y base de datos |
| Roberto Quintero | Pruebas y documentación |
| Osvaldo Solís | Aplicación web e imagen Docker |
| Luis Cortéz | Infraestructura |

Universidad Tecnológica de Panamá, Sistemas Operativos, diciembre de 2026.

## Resultados de las pruebas

### Prueba 2: Verificación de infraestructura

Se comprobó mediante `docker compose ps` que Flask estaba activo y MariaDB presentaba el estado healthy. Se verificó la existencia de la red red_interna y del volumen db_data mediante `docker network ls` y `docker volume ls`. Los logs de Flask mostraron respuestas HTTP 200 y 304, mientras que MariaDB indicó que estaba preparada para recibir conexiones.

Resultado satisfactorio.

### Prueba 3: Registro de incidencias

Se registraron dos incidencias: TCK-001 (PC-LAB-01, sin Internet, Abierto) y TCK-002 (PC-LAB-02, fallo de teclado, Resuelto). Ambos registros se almacenaron y visualizaron correctamente.

### Prueba 4: Persistencia de datos

Se eliminaron y recrearon los contenedores sin borrar el volumen db_data. El identificador del contenedor web cambio de 563ef72e4f6e a fdd4f6cd8d52. Ambas incidencias conservaron sus datos y estados originales. Resultado satisfactorio.

### Prueba 5: Diagnóstico y recuperación

Se realizó una prueba adicional de fallo controlado deteniendo MariaDB mediante `docker compose stop db`. El contenedor web permaneció activo, pero la aplicación presentó un error HTTP 500.

Mediante `docker compose ps -a` se identificó que MariaDB estaba detenida. Los logs obtenidos con `docker compose logs web --tail 15` mostraron un error OperationalError 2003 y un fallo temporal de resolución del nombre db.

Se restauró el servicio mediante `docker compose start db` y se verificó su estado healthy con `docker compose ps`. Al actualizar el navegador, la aplicación volvió a funcionar y las incidencias TCK-001 y TCK-002 conservaron sus datos y estados originales.

Resultado satisfactorio: fallo identificado, diagnosticado y corregido sin pérdida de datos.

### Verificación de seguridad

El archivo .env esta excluido mediante .gitignore y no aparece en el historial de Git consultado. El puerto 3306 de MariaDB no esta publicado hacia el host.

Mediante `sudo ss -tlnp` se confirmó que el puerto 8080 escucha en el host mediante docker-proxy y que el puerto 3306 no está publicado.

## Evidencias de las pruebas

- [Prueba 1: Construcción de la imagen](docs/01_construccion_imagen.png)
- [Prueba 2: Contenedores activos](docs/02_contenedores_activos.png)
- [Prueba 3: Registro de incidencias](docs/03_registro_incidencias.png)
- [Prueba 4: Eliminación de contenedores](docs/04_eliminacion_contenedores.png)
- [Prueba 4: Recreación de contenedores](docs/05_recreacion_contenedores.png)
- [Prueba 4: Persistencia verificada](docs/06_persistencia_verificada.png)
- [Verificación de seguridad](docs/07_verificacion_seguridad.png)

- [Prueba 2: Verificación de infraestructura](docs/08_verificacion_infraestructura.png)
- [Prueba 2: Verificación de logs](docs/09_verificacion_logs.png)
- [Prueba 5: Fallo controlado](docs/10_fallo_controlado.png)
- [Prueba 5: Error de la aplicación](docs/11_error_aplicacion.png)
- [Prueba 5: Diagnóstico del fallo](docs/12_diagnostico_fallo.png)
- [Prueba 5: Restauración del servicio](docs/13_restauracion_servicio.png)
- [Prueba 5: Recuperación verificada](docs/14_recuperacion_verificada.png)
- [Verificación de puertos](docs/15_verificacion_puertos.png)

## Informe técnico

[Descargar informe técnico del Equipo 4 (PDF)](docs/Informe_Tecnico_Equipo_4.pdf)
