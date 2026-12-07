CREATE TABLE IF NOT EXISTS alojamientos (
    id_alojamiento SERIAL PRIMARY KEY,
    nombre VARCHAR(120) NOT NULL,
    zona VARCHAR(60) NOT NULL CHECK (zona IN ('Centro', 'Sopocachi', 'Miraflores', 'Calacoto', 'Zona Sur')),
    direccion VARCHAR(180) NOT NULL,
    precio_noche NUMERIC(10, 2) NOT NULL CHECK (precio_noche > 0),
    habitaciones_disponibles INT NOT NULL CHECK (habitaciones_disponibles >= 0),
    activo BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE TABLE IF NOT EXISTS reservas (
    id_reserva SERIAL PRIMARY KEY,
    id_alojamiento INT NOT NULL REFERENCES alojamientos(id_alojamiento) ON DELETE RESTRICT,
    huesped_nombre VARCHAR(120) NOT NULL,
    huesped_correo VARCHAR(150) NOT NULL,
    fecha_entrada DATE NOT NULL,
    fecha_salida DATE NOT NULL,
    habitaciones INT NOT NULL CHECK (habitaciones > 0),
    estado VARCHAR(20) NOT NULL DEFAULT 'confirmada' CHECK (estado IN ('pendiente', 'confirmada', 'cancelada')),
    creado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_fechas CHECK (fecha_salida > fecha_entrada)
);
INSERT INTO alojamientos (nombre, zona, direccion, precio_noche, habitaciones_disponibles) VALUES
('Hotel Prado Central', 'Centro', 'Av. Mariscal Santa Cruz 1240', 320.00, 8),
('Hostal Mirador Sopocachi', 'Sopocachi', 'Plaza Abaroa 45', 190.00, 5),
('Suites Miraflores Plaza', 'Miraflores', 'Av. Busch 890', 260.00, 6),
('Apart Hotel Calacoto Sur', 'Calacoto', 'Calle 15 de Calacoto 210', 410.00, 4),
('Posada Valle del Sol', 'Zona Sur', 'Av. Ballivian 1320', 230.00, 7)
ON CONFLICT DO NOTHING;
INSERT INTO reservas (id_alojamiento, huesped_nombre, huesped_correo, fecha_entrada, fecha_salida, habitaciones, estado) VALUES
(1, 'Carlos Mamani', 'carlos.m@ejemplo.bo', '2026-12-10', '2026-12-12', 1, 'confirmada'),
(2, 'Lucia Quispe', 'lucia.q@ejemplo.bo', '2026-12-15', '2026-12-17', 2, 'pendiente')
ON CONFLICT DO NOTHING;
