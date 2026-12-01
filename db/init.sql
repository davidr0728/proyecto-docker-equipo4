-- Script de inicialización. La imagen de MariaDB lo ejecuta SOLO la primera vez,
-- cuando el volumen de datos está vacío (carpeta /docker-entrypoint-initdb.d).
-- Se ejecuta ya dentro de la base indicada en MARIADB_DATABASE.
CREATE TABLE IF NOT EXISTS incidencias (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    ticket          VARCHAR(20)  NOT NULL UNIQUE,
    equipo_afectado VARCHAR(100) NOT NULL,
    descripcion     TEXT         NOT NULL,
    estado          VARCHAR(20)  NOT NULL DEFAULT 'Abierto',
    creado_en       TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);
