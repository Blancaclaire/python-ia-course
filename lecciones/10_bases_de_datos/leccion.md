# Lección 10 · Bases de datos con SQL (sqlite3)

## Por qué importa para IA
Un modelo de lenguaje **no recuerda nada** entre una conversación y otra. Si quieres que tu agente tenga memoria, guarde notas, consulte un catálogo de productos o lea los pedidos de un cliente, esos datos tienen que vivir en algún sitio: una **base de datos**.

Además, muchas herramientas MCP que construirás son literalmente «una función que consulta una base de datos»: *buscar clientes*, *guardar una nota*, *listar tickets abiertos*... El modelo pide la herramienta, tu código hace la consulta y le devuelve los resultados.

En esta lección usarás **SQLite** con el módulo `sqlite3`, que **viene incluido con Python** y no necesita instalar ni arrancar ningún servidor: la base de datos entera es un único fichero (o incluso vive solo en memoria). Es perfecto para aprender.

**Lo bueno:** lo que aprendas aquí sirve casi igual para bases de datos «de empresa» como PostgreSQL o MySQL. Solo cambia la librería con la que te conectas (`psycopg`, `mysql-connector`, o SQLAlchemy); el lenguaje SQL y la forma de trabajar son los mismos.

## Qué es una base de datos (y qué es SQL)
- **Base de datos**: un programa (o fichero) especializado en guardar datos de forma ordenada, buscarlos muy rápido y no perderlos.
- **Base de datos relacional**: la que organiza los datos en **tablas**. Es el tipo más común.
- **SQL** (*Structured Query Language*): el idioma que se usa para hablar con una base de datos relacional. No es Python: es otro lenguaje, pequeño y muy legible, que tú escribirás **dentro de textos** de Python.
- **Consulta** (*query*): cada orden SQL que mandas: «crea esta tabla», «dame las notas que contengan IA», «borra la nota 3»...

### La analogía: una hoja de cálculo
Piensa en una **tabla** como en una hoja de Excel:

| id | titulo | contenido |
|---|---|---|
| 1 | Python | lenguaje de IA |
| 2 | Compra | leche y pan |
| 3 | MCP | protocolo para herramientas de IA |

- **Tabla**: la hoja entera. Esta se llama `notas`.
- **Columna**: cada «campo» que tienen todos los registros: `id`, `titulo`, `contenido`. Cada columna tiene un **tipo** (`INTEGER` = número entero, `TEXT` = texto, `REAL` = decimal).
- **Fila** (o registro): cada elemento guardado. Aquí hay 3 filas = 3 notas.
- **Clave primaria** (*primary key*): una columna cuyo valor identifica cada fila de forma única, como el DNI. Aquí es `id`.

## Las 4 órdenes básicas de SQL
Las palabras de SQL se escriben normalmente en MAYÚSCULAS para distinguirlas (no es obligatorio, pero ayuda a leer).

**Crear una tabla** (`CREATE TABLE`):

```sql
CREATE TABLE IF NOT EXISTS notas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    contenido TEXT NOT NULL
)
```

- `IF NOT EXISTS`: créala solo si no existe ya (así no da error la segunda vez).
- `INTEGER PRIMARY KEY AUTOINCREMENT`: `id` es un número que la base de datos **pone sola** (1, 2, 3...) cada vez que insertas.
- `NOT NULL`: esa columna es obligatoria; no puede quedarse vacía (`NULL` es el «nada» de SQL, como el `None` de Python).

**Insertar una fila** (`INSERT INTO`):

```sql
INSERT INTO notas (titulo, contenido) VALUES ('Python', 'lenguaje de IA')
```

No damos el `id`: lo genera la base de datos.

**Leer filas** (`SELECT`):

```sql
SELECT id, titulo FROM notas                       -- columnas id y titulo de todas las filas
SELECT * FROM notas                                -- * = todas las columnas
SELECT * FROM notas WHERE id = 2                   -- solo las filas que cumplan la condición
SELECT * FROM notas WHERE titulo = 'MCP' OR id = 1 -- condiciones con OR / AND
SELECT * FROM notas ORDER BY id                    -- ordenadas por id (de menor a mayor)
```

**Borrar y modificar** (`DELETE` y `UPDATE`):

```sql
DELETE FROM notas WHERE id = 2
UPDATE notas SET titulo = 'Lista de la compra' WHERE id = 2
```

> ¡Cuidado! Un `DELETE` o `UPDATE` **sin `WHERE`** afecta a **todas** las filas de la tabla.

### Buscar texto con LIKE
`=` busca coincidencias exactas. Para buscar «que contenga» se usa `LIKE` con el comodín `%`, que significa «cualquier cosa (o nada)»:

```sql
SELECT * FROM notas WHERE contenido LIKE '%IA%'    -- contiene "IA" en cualquier sitio
SELECT * FROM notas WHERE titulo LIKE 'Py%'        -- empieza por "Py"
```

Con la tabla de arriba, `contenido LIKE '%IA%'` encuentra las notas 1 y 3. (En SQLite, `LIKE` no distingue mayúsculas de minúsculas para letras normales.)

## Usar SQL desde Python con sqlite3
El ciclo de vida siempre es: **conectar → ejecutar consultas → confirmar → cerrar**.

```python
import sqlite3

conn = sqlite3.connect("datos.db")      # abre (o crea) el fichero datos.db
# conn = sqlite3.connect(":memory:")    # BD temporal en memoria: desaparece al cerrar. Ideal para tests.

conn.execute("CREATE TABLE IF NOT EXISTS notas (id INTEGER PRIMARY KEY AUTOINCREMENT, titulo TEXT NOT NULL, contenido TEXT NOT NULL)")

cur = conn.execute("INSERT INTO notas (titulo, contenido) VALUES (?, ?)", ("Hola", "Mundo"))
conn.commit()                            # ¡guarda los cambios de verdad!
print(cur.lastrowid)                     # -> 1   (el id que se le asignó)

cur = conn.execute("SELECT id, titulo, contenido FROM notas")
print(cur.fetchall())                    # -> [(1, 'Hola', 'Mundo')]

conn.close()                             # cierra la conexión
```

Palabras nuevas:

- **Conexión** (`conn`): el «cable» abierto entre tu programa y la base de datos. Todo pasa por ella.
- **`conn.execute(sql, parametros)`**: manda una consulta. Devuelve un **cursor**.
- **Cursor** (`cur`): un objeto que tiene el resultado de la consulta y datos sobre ella.
- **`cur.fetchall()`**: devuelve **todas** las filas del resultado como una lista de **tuplas** (una tupla por fila, con los valores en el orden de las columnas del `SELECT`). Si no hay filas, devuelve `[]`.
- **`cur.fetchone()`**: devuelve solo la siguiente fila (o `None` si no hay).
- **`cur.lastrowid`**: tras un `INSERT`, el `id` de la fila recién creada.
- **`cur.rowcount`**: tras un `UPDATE` o `DELETE`, **cuántas filas** se vieron afectadas. Si borras un id que no existe, vale `0`.
- **`conn.commit()`**: confirma los cambios. Hasta que no haces `commit`, lo que has insertado, modificado o borrado está «a lápiz»: si el programa se cierra, se pierde.

### Analogía del commit
Es como el botón **Guardar** de un documento de Word. Puedes escribir mucho, pero si cierras sin guardar, desaparece. `SELECT` no necesita commit (solo lee); `INSERT`, `UPDATE` y `DELETE` sí.

### Convertir tuplas en diccionarios
`fetchall()` devuelve tuplas, que se leen por posición (`fila[0]`, `fila[1]`...). A menudo es más cómodo (y es lo que querrás devolver a un modelo) tener **diccionarios** con el nombre de cada columna:

```python
cur = conn.execute("SELECT id, titulo, contenido FROM notas")
filas = cur.fetchall()                      # -> [(1, 'Hola', 'Mundo')]
notas = [{"id": f[0], "titulo": f[1], "contenido": f[2]} for f in filas]
print(notas)                                # -> [{'id': 1, 'titulo': 'Hola', 'contenido': 'Mundo'}]
```

Alternativa automática: si antes de consultar pones `conn.row_factory = sqlite3.Row`, cada fila se puede convertir con `dict(fila)`.

```python
conn.row_factory = sqlite3.Row
fila = conn.execute("SELECT * FROM notas").fetchone()
dict(fila)       # -> {'id': 1, 'titulo': 'Hola', 'contenido': 'Mundo'}
```

## ⚠️ Seguridad: SIEMPRE parámetros `?`
Esto es lo más importante de la lección. Imagina que quieres buscar por un título que te pasa el usuario (o el modelo). Lo tentador es pegarlo en el SQL con un f-string:

```python
# MAL MAL MAL
titulo = input("Título: ")
conn.execute(f"SELECT * FROM notas WHERE titulo = '{titulo}'")
```

Si alguien escribe como título `'; DROP TABLE notas; --`, el SQL resultante es:

```sql
SELECT * FROM notas WHERE titulo = ''; DROP TABLE notas; --'
```

¡Acaba de **borrar tu tabla**! Esto se llama **inyección SQL**: alguien «inyecta» órdenes SQL dentro de un dato. Y aunque no haya mala intención, un simple apóstrofo como en `It's` rompe la consulta.

La solución es usar **parámetros**: escribes `?` en el SQL donde va cada valor y pasas los valores **aparte**, en una tupla. La librería se encarga de tratarlos siempre como **datos**, nunca como órdenes:

```python
# BIEN
conn.execute("SELECT * FROM notas WHERE titulo = ?", (titulo,))
conn.execute("INSERT INTO notas (titulo, contenido) VALUES (?, ?)", (titulo, contenido))
```

- Un `?` por cada valor, y en la tupla los valores **en el mismo orden**.
- Si solo hay un valor, la tupla lleva **coma al final**: `(titulo,)`. Sin la coma, `(titulo)` es solo un texto entre paréntesis, no una tupla.
- Con `LIKE`, los `%` van **dentro del valor**, no en el SQL:

```python
patron = f"%{texto}%"                      # el f-string aquí es seguro: solo construye el DATO
conn.execute("SELECT * FROM notas WHERE titulo LIKE ?", (patron,))
```

Con agentes esto es **crítico**: el texto que llega a tus herramientas lo genera un modelo (o un usuario a través del modelo). Trátalo siempre como **no fiable**.

## Bonus: with conn
`with conn:` abre un bloque que, al terminar, hace `commit` automáticamente si todo fue bien, o deshace los cambios (*rollback*) si hubo un error:

```python
with conn:
    conn.execute("INSERT INTO notas (titulo, contenido) VALUES (?, ?)", ("A", "B"))
# aquí ya se ha hecho commit
```

En el ejercicio puedes usar `conn.commit()` a mano, que es más explícito.

## Errores típicos
**1. Error de sintaxis SQL** (has escrito mal una palabra o falta una coma):

```
sqlite3.OperationalError: near "SELEC": syntax error
```

Significa: «cerca de la palabra SELEC hay algo que no entiendo». Revisa la ortografía y las comas del SQL justo en ese punto.

**2. La tabla no existe:**

```
sqlite3.OperationalError: no such table: notas
```

No has creado la tabla, o la has llamado de otra forma, o estás conectado a otra base de datos.

**3. Crear dos veces la misma tabla:**

```
sqlite3.OperationalError: table notas already exists
```

Solución: `CREATE TABLE IF NOT EXISTS`.

**4. Olvidar la coma de la tupla de un solo valor:** `(texto)` en vez de `(texto,)`. Python pasa el texto como si fuera una secuencia de letras:

```
sqlite3.ProgrammingError: Incorrect number of bindings supplied. The current statement uses 1, and there are 4 supplied.
```

Significa: «hay 1 `?` en el SQL, pero me has dado 4 valores» (las 4 letras de la palabra). También sale si el número de `?` no coincide con el de valores.

**5. Olvidar el `commit`.** **No da ningún error**: es lo peligroso. Todo parece funcionar, pero al cerrar el programa los datos desaparecen. Después de cada `INSERT`, `UPDATE` o `DELETE`, haz `conn.commit()`.

**6. Dejar vacía una columna `NOT NULL`:**

```
sqlite3.IntegrityError: NOT NULL constraint failed: notas.titulo
```

Has intentado guardar una nota sin título (o con `None`).

**7. Pegar el texto con f-string y que tenga un apóstrofo** (`It's`):

```
sqlite3.OperationalError: near "s": syntax error
```

El apóstrofo ha cerrado el texto antes de tiempo. Es la señal de que estás expuesto a inyección SQL. Solución: parámetros `?`.

**8. Poner los `%` mal:** `"... LIKE '%?%'"` no funciona (el `?` dentro de comillas ya no es un parámetro). Los `%` van en el valor: `(f"%{texto}%",)`.

---
## Tu ejercicio, paso a paso
Abre `ejercicio.py`. Hay **cuatro funciones**. Todas reciben `conn`, una conexión ya abierta (en los tests es una BD en memoria). Tú **no** tienes que llamar a `sqlite3.connect` ni a `conn.close`.

### Tarea 1 · crear_tabla(conn)
**Qué pide:** crear, si no existe, la tabla `notas` con tres columnas: `id` (entero, clave primaria, autoincremental), `titulo` (texto obligatorio) y `contenido` (texto obligatorio). No devuelve nada.

**Conceptos:** `conn.execute(...)` con un `CREATE TABLE IF NOT EXISTS`. Un `commit` después no hace daño.

**Ejemplo parecido (no es la solución):**

```python
def crear_tabla_tareas(conn):
    conn.execute(
        "CREATE TABLE IF NOT EXISTS tareas ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "descripcion TEXT NOT NULL, hecha INTEGER NOT NULL)"
    )
```

(Truco de Python: varios textos seguidos entre paréntesis se pegan solos en uno. Así el SQL largo se lee mejor.)

### Tarea 2 · insertar_nota(conn, titulo, contenido)
**Qué pide:** guardar una nota nueva y **devolver su id**.

- Primera nota insertada -> devuelve `1`; la segunda -> `2`.

**Conceptos:** `INSERT INTO ... VALUES (?, ?)` con una tupla de 2 valores, `conn.commit()` y `cur.lastrowid`.

**Ejemplo parecido (no es la solución):**

```python
def insertar_tarea(conn, descripcion):
    cur = conn.execute("INSERT INTO tareas (descripcion, hecha) VALUES (?, ?)", (descripcion, 0))
    conn.commit()
    return cur.lastrowid
```

### Tarea 3 · buscar_notas(conn, texto)
**Qué pide:** devolver las notas cuyo `titulo` **o** `contenido` contengan `texto`, ordenadas por id, como **lista de diccionarios** con las claves `"id"`, `"titulo"` y `"contenido"`.

- Con las notas `("Python", "lenguaje de IA")`, `("Compra", "leche y pan")`, `("MCP", "protocolo para herramientas de IA")`, buscar `"IA"` -> `[{"id": 1, "titulo": "Python", ...}, {"id": 3, "titulo": "MCP", ...}]`
- Buscar `"zzz"` -> `[]`
- El test también busca `"'; DROP TABLE notas; --"` y `"It's"`: si usas parámetros `?`, funcionará sin más.

**Conceptos:** `SELECT ... WHERE ... LIKE ? OR ... LIKE ? ORDER BY id`, el patrón `f"%{texto}%"` pasado **dos veces** en la tupla (uno por cada `?`), `fetchall()` y una *list comprehension* que convierte cada tupla en diccionario.

**Ejemplo parecido (no es la solución):**

```python
def tareas_que_empiezan_por(conn, inicio):
    patron = f"{inicio}%"
    cur = conn.execute(
        "SELECT id, descripcion FROM tareas WHERE descripcion LIKE ? ORDER BY id",
        (patron,),
    )
    return [{"id": f[0], "descripcion": f[1]} for f in cur.fetchall()]
```

### Tarea 4 · borrar_nota(conn, id_nota)
**Qué pide:** borrar la nota con ese id y devolver `True` si existía (se borró algo) o `False` si no.

- Insertas una nota (id 1) y llamas `borrar_nota(conn, 1)` -> `True`
- Vuelves a llamar `borrar_nota(conn, 1)` -> `False` (ya no existe)

**Conceptos:** `DELETE FROM ... WHERE id = ?` con la tupla de un solo valor (¡la coma!), `conn.commit()` y `cur.rowcount > 0`, que ya es un `True`/`False`.

**Ejemplo parecido (no es la solución):**

```python
def marcar_hecha(conn, id_tarea):
    cur = conn.execute("UPDATE tareas SET hecha = 1 WHERE id = ?", (id_tarea,))
    conn.commit()
    return cur.rowcount == 1
```

Cuando termines, comprueba tu trabajo con:

```
python aprender.py comprobar 10
```
