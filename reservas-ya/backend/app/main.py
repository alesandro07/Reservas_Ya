import os
from typing import Optional
from fastapi import FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import psycopg
from psycopg.rows import dict_row

app = FastAPI(
    title="Reservas Ya API",
    version="1.0.0",
    description="API de consulta de alojamientos en La Paz y gestion de reservas."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_conn():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "db"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME", "reservas_db"),
        user=os.getenv("DB_USER", "reservas_user"),
        password=os.getenv("DB_PASSWORD", ""),
        row_factory=dict_row,
    )

def require_session(authorization: Optional[str] = Header(default=None)):
    if not authorization or not authorization.strip():
        raise HTTPException(status_code=401, detail="Sesion requerida: envie cabecera Authorization")
    return authorization

class ReservaCreate(BaseModel):
    id_alojamiento: int = Field(..., gt=0)
    huesped_nombre: str = Field(..., min_length=2, max_length=120)
    huesped_correo: str = Field(..., min_length=5, max_length=150)
    fecha_entrada: str
    fecha_salida: str
    habitaciones: int = Field(..., gt=0)

class ReservaEstadoUpdate(BaseModel):
    estado: str = Field(..., pattern="^(pendiente|confirmada|cancelada)$")

@app.get("/health")
def health():
    return {"status": "ok", "servicio": "backend-reservas-ya"}

@app.get("/api/alojamientos")
def listar_alojamientos(zona: Optional[str] = Query(default=None)):
    with get_conn() as conn:
        with conn.cursor() as cur:
            if zona:
                cur.execute(
                    "SELECT * FROM alojamientos WHERE activo = TRUE AND zona = %s ORDER BY id_alojamiento",
                    (zona,),
                )
            else:
                cur.execute("SELECT * FROM alojamientos WHERE activo = TRUE ORDER BY id_alojamiento")
            return cur.fetchall()

@app.get("/api/reservas")
def listar_reservas(authorization: Optional[str] = Header(default=None)):
    require_session(authorization)
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT r.*, a.nombre AS alojamiento_nombre, a.zona
                FROM reservas r
                JOIN alojamientos a ON r.id_alojamiento = a.id_alojamiento
                ORDER BY r.id_reserva DESC
            """)
            return cur.fetchall()

@app.post("/api/reservas", status_code=201)
def crear_reserva(payload: ReservaCreate, authorization: Optional[str] = Header(default=None)):
    require_session(authorization)
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM alojamientos WHERE id_alojamiento = %s", (payload.id_alojamiento,))
            aloj = cur.fetchone()
            if not aloj:
                raise HTTPException(status_code=404, detail="Alojamiento no encontrado")
            if aloj["habitaciones_disponibles"] < payload.habitaciones:
                raise HTTPException(status_code=409, detail="No hay suficientes habitaciones disponibles")

            cur.execute(
                """
                INSERT INTO reservas (id_alojamiento, huesped_nombre, huesped_correo, fecha_entrada, fecha_salida, habitaciones, estado)
                VALUES (%s, %s, %s, %s, %s, %s, 'confirmada')
                RETURNING *
                """,
                (
                    payload.id_alojamiento,
                    payload.huesped_nombre,
                    payload.huesped_correo,
                    payload.fecha_entrada,
                    payload.fecha_salida,
                    payload.habitaciones,
                ),
            )
            nueva = cur.fetchone()
            cur.execute(
                "UPDATE alojamientos SET habitaciones_disponibles = habitaciones_disponibles - %s WHERE id_alojamiento = %s",
                (payload.habitaciones, payload.id_alojamiento),
            )
            conn.commit()
            return nueva

@app.patch("/api/reservas/{id_reserva}")
def actualizar_estado_reserva(
    id_reserva: int,
    payload: ReservaEstadoUpdate,
    authorization: Optional[str] = Header(default=None),
):
    require_session(authorization)
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE reservas SET estado = %s WHERE id_reserva = %s RETURNING *", (payload.estado, id_reserva))
            actualizada = cur.fetchone()
            if not actualizada:
                raise HTTPException(status_code=404, detail="Reserva no encontrada")
            conn.commit()
            return actualizada