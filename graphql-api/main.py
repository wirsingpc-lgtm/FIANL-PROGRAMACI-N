import sqlite3
from typing import List
import strawberry
from fastapi import FastAPI
from strawberry.fastapi import GraphQLRouter

DB_PATH = "/data/libros.db"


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


@strawberry.type
class Libro:
    id: int
    titulo: str
    autor: str
    anio_publicacion: int


@strawberry.type
class Query:
    @strawberry.field
    def libros(self) -> List[Libro]:
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        cursor.execute("SELECT id, titulo, autor, anio_publicacion FROM libros")
        filas = cursor.fetchall()
        conexion.close()

        return [
            Libro(
                id=fila[0],
                titulo=fila[1],
                autor=fila[2],
                anio_publicacion=fila[3]
            )
            for fila in filas
        ]

    @strawberry.field
    def libro(self, id: int) -> Libro | None:
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        cursor.execute(
            "SELECT id, titulo, autor, anio_publicacion FROM libros WHERE id = ?",
            (id,)
        )

        fila = cursor.fetchone()
        conexion.close()

        if fila is None:
            return None

        return Libro(
            id=fila[0],
            titulo=fila[1],
            autor=fila[2],
            anio_publicacion=fila[3]
        )


@strawberry.type
class Mutation:
    @strawberry.mutation
    def crear_libro(self, titulo: str, autor: str, anio_publicacion: int) -> Libro:
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        cursor.execute(
            "INSERT INTO libros (titulo, autor, anio_publicacion) VALUES (?, ?, ?)",
            (titulo, autor, anio_publicacion)
        )

        conexion.commit()
        libro_id = cursor.lastrowid
        conexion.close()

        return Libro(
            id=libro_id,
            titulo=titulo,
            autor=autor,
            anio_publicacion=anio_publicacion
        )


crear_tabla()

schema = strawberry.Schema(query=Query, mutation=Mutation)

app = FastAPI(title="Microservicio GraphQL - Catálogo de Libros")

graphql_app = GraphQLRouter(schema)
app.include_router(graphql_app, prefix="/graphql")