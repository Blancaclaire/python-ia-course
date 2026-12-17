import sqlite3

PISTAS = [
    "crear_tabla: es una sola llamada a conn.execute con el SQL: \"CREATE TABLE IF NOT EXISTS notas (id INTEGER PRIMARY KEY AUTOINCREMENT, titulo TEXT NOT NULL, contenido TEXT NOT NULL)\". Las columnas van separadas por comas.",
    "insertar_nota: pon un ? por cada valor y pásalos aparte en una tupla: cur = conn.execute(\"INSERT INTO notas (titulo, contenido) VALUES (?, ?)\", (titulo, contenido)). Luego conn.commit() y return cur.lastrowid",
    "buscar_notas (idea): el comodín % va DENTRO del valor, no en el SQL. patron = f\"%{texto}%\". Como hay dos ? (titulo LIKE ? OR contenido LIKE ?), la tupla lleva el patrón dos veces: (patron, patron).",
    "buscar_notas (código): cur = conn.execute(\"SELECT id, titulo, contenido FROM notas WHERE titulo LIKE ? OR contenido LIKE ? ORDER BY id\", (patron, patron)); return [{\"id\": f[0], \"titulo\": f[1], \"contenido\": f[2]} for f in cur.fetchall()]",
    "borrar_nota: cur = conn.execute(\"DELETE FROM notas WHERE id = ?\", (id_nota,)) (¡la coma de la tupla!); conn.commit(); return cur.rowcount > 0  (rowcount = filas borradas)",
]


def _conn(ej):
    conn = sqlite3.connect(":memory:")
    ej.crear_tabla(conn)
    return conn


def test_insertar(ej):
    conn = _conn(ej)
    assert ej.insertar_nota(conn, "Uno", "primera") == 1
    assert ej.insertar_nota(conn, "Dos", "segunda") == 2


def test_buscar(ej):
    conn = _conn(ej)
    ej.insertar_nota(conn, "Python", "lenguaje de IA")
    ej.insertar_nota(conn, "Compra", "leche y pan")
    ej.insertar_nota(conn, "MCP", "protocolo para herramientas de IA")
    r = ej.buscar_notas(conn, "IA")
    assert [n["titulo"] for n in r] == ["Python", "MCP"], f"resultado: {r!r}"
    assert set(r[0]) == {"id", "titulo", "contenido"}, "cada nota debe ser un dict con id, titulo y contenido"
    assert ej.buscar_notas(conn, "zzz") == []


def test_no_inyeccion_sql(ej):
    conn = _conn(ej)
    ej.insertar_nota(conn, "a", "b")
    ej.buscar_notas(conn, "'; DROP TABLE notas; --")
    assert ej.buscar_notas(conn, "a"), "¡la tabla ha desaparecido! Usa parámetros ? y no f-strings en el SQL"


def test_comilla_en_texto(ej):
    conn = _conn(ej)
    ej.insertar_nota(conn, "It's", "con comilla")
    assert len(ej.buscar_notas(conn, "It's")) == 1


def test_borrar(ej):
    conn = _conn(ej)
    i = ej.insertar_nota(conn, "x", "y")
    assert ej.borrar_nota(conn, i) is True
    assert ej.borrar_nota(conn, i) is False
