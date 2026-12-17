import sqlite3

# ---------------------------------------------------------------------------
# Lección 10 · Bases de datos con SQL (sqlite3)
# Todas las funciones reciben `conn`: una conexión YA ABIERTA a la base de
# datos (en los tests es sqlite3.connect(":memory:")). No hace falta que
# llames a sqlite3.connect ni a conn.close.
#
# Regla de oro: los valores NUNCA se pegan al SQL con f-strings. Se ponen
# signos ? en el SQL y los valores van aparte, en una tupla:
#     conn.execute("... WHERE id = ?", (id_nota,))     <- ojo a la coma final
# ---------------------------------------------------------------------------


# TAREA 1 -------------------------------------------------------------------
def crear_tabla(conn: sqlite3.Connection) -> None:
    """Crea (si no existe) la tabla `notas` con estas tres columnas:

      id         INTEGER PRIMARY KEY AUTOINCREMENT   (número que la BD pone sola)
      titulo     TEXT NOT NULL                       (texto obligatorio)
      contenido  TEXT NOT NULL                       (texto obligatorio)

    Qué hacer: un conn.execute("CREATE TABLE IF NOT EXISTS notas (...)")
    con las columnas separadas por comas. Opcional: conn.commit() después.
    No devuelve nada.
    """
    ...


# TAREA 2 -------------------------------------------------------------------
def insertar_nota(conn: sqlite3.Connection, titulo: str, contenido: str) -> int:
    """Inserta una nota nueva y devuelve el id que le ha dado la BD.

    Qué hacer:
      1. cur = conn.execute("INSERT INTO notas (titulo, contenido) VALUES (?, ?)", <tupla>)
         donde <tupla> lleva titulo y contenido, en ese orden.
      2. conn.commit()   (si no, el cambio no se guarda)
      3. Devolver cur.lastrowid

    Ejemplo (tabla vacía):
      insertar_nota(conn, "Uno", "primera")   ->  1
      insertar_nota(conn, "Dos", "segunda")   ->  2
    """
    ...


# TAREA 3 -------------------------------------------------------------------
def buscar_notas(conn: sqlite3.Connection, texto: str) -> list[dict]:
    """Devuelve las notas cuyo titulo O contenido CONTENGA `texto`.

    Qué hacer:
      1. Construir el patrón:  patron = f"%{texto}%"   (% = "cualquier cosa")
      2. SELECT id, titulo, contenido FROM notas
         WHERE titulo LIKE ? OR contenido LIKE ? ORDER BY id
         pasando (patron, patron) como parámetros (hay dos ?).
      3. Convertir cada fila (una tupla) en un dict:
         {"id": fila[0], "titulo": fila[1], "contenido": fila[2]}
         y devolver la lista de dicts (vacía [] si no hay ninguna).

    Ejemplo, con las notas ("Python", "lenguaje de IA"), ("Compra", "leche y pan")
    y ("MCP", "protocolo para herramientas de IA"):
      buscar_notas(conn, "IA")   ->  [{"id": 1, "titulo": "Python", "contenido": "lenguaje de IA"},
                                      {"id": 3, "titulo": "MCP", "contenido": "protocolo para herramientas de IA"}]
      buscar_notas(conn, "zzz")  ->  []

    El patrón va como PARÁMETRO, no pegado al SQL: así textos como "It's" o
    "'; DROP TABLE notas; --" no rompen nada.
    """
    ...


# TAREA 4 -------------------------------------------------------------------
def borrar_nota(conn: sqlite3.Connection, id_nota: int) -> bool:
    """Borra la nota con ese id. Devuelve True si existía, False si no.

    Qué hacer:
      1. cur = conn.execute("DELETE FROM notas WHERE id = ?", (id_nota,))
      2. conn.commit()
      3. Devolver cur.rowcount > 0   (rowcount = cuántas filas se borraron)

    Ejemplo:
      borrar_nota(conn, 1)   ->  True    (la nota 1 existía y se ha borrado)
      borrar_nota(conn, 1)   ->  False   (ya no existe)
    """
    ...
