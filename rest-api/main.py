from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import sqlite3

app = FastAPI(
    title="Microservicio REST - Catálogo de Libros",
    root_path="/rest"
)

DB_PATH = "/data/libros.db"


class LibroEntrada(BaseModel):
    titulo: str = Field(..., min_length=1)
    autor: str = Field(..., min_length=1)
    anio_publicacion: int = Field(..., gt=0)


class LibroRespuesta(LibroEntrada):
    id: int


def obtener_conexion():
    return sqlite3.connect(DB_PATH)


def crear_tabla():
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS libros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            autor TEXT NOT NULL,
            anio_publicacion INTEGER NOT NULL
        )
    """)
    conexion.commit()
    conexion.close()


@app.on_event("startup")
def iniciar_servicio():
    crear_tabla()


@app.get("/")
def inicio():
    return {"mensaje": "Microservicio REST funcionando correctamente"}


@app.post("/libros", response_model=LibroRespuesta)
def crear_libro(libro: LibroEntrada):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        "INSERT INTO libros (titulo, autor, anio_publicacion) VALUES (?, ?, ?)",
        (libro.titulo, libro.autor, libro.anio_publicacion)
    )

    conexion.commit()
    libro_id = cursor.lastrowid
    conexion.close()

    return LibroRespuesta(
        id=libro_id,
        titulo=libro.titulo,
        autor=libro.autor,
        anio_publicacion=libro.anio_publicacion
    )


@app.get("/libros", response_model=list[LibroRespuesta])
def listar_libros():
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("SELECT id, titulo, autor, anio_publicacion FROM libros")
    filas = cursor.fetchall()
    conexion.close()

    return [
        LibroRespuesta(
            id=fila[0],
            titulo=fila[1],
            autor=fila[2],
            anio_publicacion=fila[3]
        )
        for fila in filas
    ]


@app.get("/libros/{libro_id}", response_model=LibroRespuesta)
def obtener_libro(libro_id: int):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        "SELECT id, titulo, autor, anio_publicacion FROM libros WHERE id = ?",
        (libro_id,)
    )

    fila = cursor.fetchone()
    conexion.close()

    if fila is None:
        raise HTTPException(status_code=404, detail="Libro no encontrado")

    return LibroRespuesta(
        id=fila[0],
        titulo=fila[1],
        autor=fila[2],
        anio_publicacion=fila[3]
    )