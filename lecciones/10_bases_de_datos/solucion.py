import sqlite3


def crear_tabla(conn: sqlite3.Connection) -> None:
    conn.execute(
        "CREATE TABLE IF NOT EXISTS notas ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "titulo TEXT NOT NULL, contenido TEXT NOT NULL)"
    )
    conn.commit()


def insertar_nota(conn: sqlite3.Connection, titulo: str, contenido: str) -> int:
    cur = conn.execute("INSERT INTO notas (titulo, contenido) VALUES (?, ?)", (titulo, contenido))
    conn.commit()
    return cur.lastrowid


def buscar_notas(conn: sqlite3.Connection, texto: str) -> list[dict]:
    patron = f"%{texto}%"
    cur = conn.execute(
        "SELECT id, titulo, contenido FROM notas "
        "WHERE titulo LIKE ? OR contenido LIKE ? ORDER BY id",
        (patron, patron),
    )
    return [{"id": f[0], "titulo": f[1], "contenido": f[2]} for f in cur.fetchall()]


def borrar_nota(conn: sqlite3.Connection, id_nota: int) -> bool:
    cur = conn.execute("DELETE FROM notas WHERE id = ?", (id_nota,))
    conn.commit()
    return cur.rowcount > 0
