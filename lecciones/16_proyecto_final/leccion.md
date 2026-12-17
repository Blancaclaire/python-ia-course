# Lección 16 · Proyecto final: tu agente con MCP y base de datos

## Qué vas a hacer
Ya tienes todas las piezas. En esta lección las unes **tú** en un proyecto propio: un **«Asistente de notas»**, un agente al que le hablas en lenguaje normal ("apúntame que mañana llamo a Luis", "¿qué notas tengo sobre Luis?") y que guarda y busca notas en una base de datos SQLite usando herramientas MCP.

Esta lección no tiene `ejercicio.py` ni corrector automático: el proyecto es tuyo. Pero no estarás solo: está dividido en **hitos** pequeños. Un **hito** es una meta intermedia que puedes comprobar antes de seguir. Cada hito dice qué construir, qué lecciones repasar y **cómo comprobar que funciona**. No pases al siguiente hasta que el anterior funcione: así, si algo falla, sabrás que el problema está en lo último que tocaste.

---

## La idea general
```
  tú escribes: "apunta que mañana llamo a Luis"
        │
        ▼
 ┌──────────── agente.py (HOST) ─────────────┐
 │  bucle de agente (lección 13)             │
 │  modelo: falso primero, real después (11) │
 │  cliente MCP (lección 15)                 │
 └───────────────┬───────────────────────────┘
                 │ MCP por stdio
                 ▼
 ┌──────── servidor_notas.py (SERVIDOR) ─────┐
 │  FastMCP (lección 14)                     │
 │  tools: crear_nota, buscar_notas,         │
 │         borrar_nota                       │
 └───────────────┬───────────────────────────┘
                 │ sqlite3 (lección 10)
                 ▼
             notas.db
```

---

## Estructura de ficheros sugerida
Crea una carpeta nueva, fuera de `lecciones`, por ejemplo `mi_agente`, con estos ficheros:

```
mi_agente/
├── servidor_notas.py   # Hito 1: servidor MCP con las tools sobre SQLite
├── cliente.py          # Hito 2: funciones para conectarse al servidor
├── modelo_falso.py     # Hito 3: modelo de mentira para probar el bucle
├── agente.py           # Hitos 3 y 4: el bucle de agente y el programa principal
├── config.py           # Hito 5: dataclass con la configuración
├── .env                # Hito 4: tu clave de API (¡nunca la subas a internet!)
├── notas.db            # la crea SQLite sola la primera vez
└── test_proyecto.py    # Hito 6 (opcional): tus propios tests
```

Puedes usar el entorno virtual del curso: ejecuta todo con `..\.venv\Scripts\python` (o la ruta completa a `.venv\Scripts\python.exe`), que ya tiene `mcp` instalado.

---

## Hito 1 · El servidor de notas (`servidor_notas.py`)
**Lecciones:** 4 (funciones y type hints), 8 (decoradores), 10 (SQLite), 14 (servidor MCP).

**Qué construir:** un servidor `FastMCP("notas")` con tres tools que trabajen sobre un fichero `notas.db`:

| Tool | Qué hace | Ejemplo |
|------|----------|---------|
| `crear_nota(titulo: str, contenido: str) -> int` | Inserta una nota y devuelve su id. | `crear_nota("Luis", "llamar mañana")` -> `1` |
| `buscar_notas(texto: str) -> list[dict]` | Devuelve las notas cuyo título o contenido contienen el texto. | `buscar_notas("Luis")` -> `[{"id": 1, "titulo": "Luis", ...}]` |
| `borrar_nota(id_nota: int) -> bool` | Borra una nota; `True` si existía. | `borrar_nota(1)` -> `True` |

**Pistas:**

- Reutiliza tus funciones de la lección 10 (`crear_tabla`, `insertar_nota`, `buscar_notas`, `borrar_nota`). La diferencia es que aquellas recibían la conexión `conn` como parámetro. Una tool MCP **no** puede recibir una conexión (el modelo no sabe qué es eso), así que dentro de cada tool abre la conexión con `sqlite3.connect(...)`, llama a tu función de la lección 10 y ciérrala.
- Cuidado con los nombres repetidos: si copias la función `buscar_notas(conn, texto)` de la lección 10 y además defines la tool `buscar_notas(texto)`, la segunda tapa a la primera. Renombra la copia, por ejemplo `_buscar_en_bd(conn, texto)`.
- Escribe docstrings claras: es lo único que el modelo leerá para decidir qué tool usar. Por ejemplo: "Busca notas cuyo título o contenido contengan el texto indicado."
- Crea la tabla al arrancar (antes de `mcp.run()`), por si `notas.db` no existe todavía.
- Usa una **ruta absoluta** para la base de datos, construida a partir de la carpeta del script: `Path(__file__).parent / "notas.db"`. Si no, cuando VS Code lance tu servidor desde otra carpeta, se creará un `notas.db` nuevo en un sitio inesperado.
- Recuerda: **nada de `print()`** en el servidor. Si necesitas depurar, `print(..., file=sys.stderr)`.

**Cómo comprobarlo:**

**Prueba A · las funciones, sin MCP.** Las funciones decoradas con `@mcp.tool()` siguen siendo funciones normales, así que puedes importarlas y llamarlas en una consola de Python:
```python
from servidor_notas import crear_nota, buscar_notas, borrar_nota
nuevo = crear_nota("Prueba", "hola")
buscar_notas("hola")     # -> [{'id': ..., 'titulo': 'Prueba', 'contenido': 'hola'}]
borrar_nota(nuevo)       # -> True
borrar_nota(nuevo)       # -> False  (ya no existe)
```

**Prueba B · lo que verá el modelo**, como en los tests de la lección 14:
```python
import asyncio
from servidor_notas import mcp
herramientas = asyncio.run(mcp.list_tools())
[t.name for t in herramientas]   # -> ['crear_nota', 'buscar_notas', 'borrar_nota']
```

**Prueba C · el Inspector.** Si tienes Node.js: `npx @modelcontextprotocol/inspector ..\.venv\Scripts\python servidor_notas.py`.

---

## Hito 2 · El cliente (`cliente.py`)
**Lecciones:** 9 (async), 12 (esquemas), 15 (cliente MCP).

**Qué construir:** funciones `async` que se conecten a `servidor_notas.py`:

- Una que liste las herramientas y las devuelva en formato de esquema `{"name", "description", "parameters"}` (como `obtener_esquemas` de la lección 15).
- Una que llame a una herramienta y devuelva el texto del resultado (como `llamar_herramienta`).

**Pista importante:** en la lección 15 cada función abría y cerraba su propia conexión. Para el agente es mejor abrir **una sola sesión** y usarla durante toda la conversación. Una forma sencilla: que la función principal del agente abra los dos `async with` y, dentro, haga todo el trabajo pasándole la `sesion` a quien la necesite.

**Cómo comprobarlo:** un pequeño `main` al final de `cliente.py`:
```python
async def main():
    esquemas = await obtener_esquemas("servidor_notas.py")
    print([e["name"] for e in esquemas])    # -> ['crear_nota', 'buscar_notas', 'borrar_nota']
    print(await llamar_herramienta("servidor_notas.py", "buscar_notas", {"texto": "hola"}))
    # -> un texto con las notas encontradas (o "[]" si no hay ninguna)

if __name__ == "__main__":
    asyncio.run(main())
```
Si sale `McpError: Connection closed`, ejecuta `python servidor_notas.py` a mano para ver el error de Python.

---

## Hito 3 · El cerebro con un modelo falso (`modelo_falso.py` y `agente.py`)
**Lecciones:** 13 (bucle de agente), 15 (cómo encaja con el agente).

**Qué construir:**

1. Copia tu `ejecutar_agente` de la lección 13 a `agente.py` y conviértelo en `async def`.
2. Cambia el paso de **Actuar**: en vez de `herramientas[nombre](**argumentos)`, usa `await sesion.call_tool(nombre, argumentos)` y quédate con `content[0].text`. Si `isError` es `True`, conviértelo en `"error: ..."`.
3. Escribe en `modelo_falso.py` un modelo de mentira, como los de los tests de la lección 13, que primero pida `crear_nota` y, cuando vea el mensaje `"tool"`, conteste con texto.

**Por qué empezar con un modelo falso:** porque así, si algo falla, sabes que el problema está en tu bucle o en MCP, no en la API del LLM. Y no gastas dinero mientras depuras.

**Cómo comprobarlo:** ejecuta el agente con el modelo falso y comprueba dos cosas: que la respuesta final es la que esperas (por ejemplo `"Nota guardada con id 3"`), y que la nota está de verdad en la base de datos (llamando a `buscar_notas` como en el hito 1). Añade un `print(..., file=sys.stderr)` dentro del bucle para ver cada paso.

---

## Hito 4 · El cerebro de verdad: un LLM real
**Lecciones:** 5 (`.env` y variables de entorno), 11 (APIs de LLM), 12 (esquemas).

**Qué construir:** una función `modelo_real(mensajes)` que sustituya al falso y devuelva el **mismo formato** (`{"tipo": "texto", ...}` o `{"tipo": "herramienta", ...}`):

1. Lee la clave de API de `.env` (lección 5). Nunca la escribas dentro del código.
2. Construye el payload con `construir_payload` (lección 11) y añade los esquemas de las tools. En la API de OpenAI van en la clave `"tools"`, cada uno envuelto como `{"type": "function", "function": esquema}`.
3. Envíalo con tu `llamar_api` de la lección 11 (o con `httpx`). Sirve OpenAI, Azure OpenAI u Ollama en local (Ollama es gratis y no necesita clave).
4. Si la respuesta trae `tool_calls`, conviértela a `{"tipo": "herramienta", "nombre": ..., "argumentos": ...}`. Ojo: los argumentos llegan como **texto JSON**; conviértelos a diccionario con `json.loads(...)` (lección 5). Si no, devuelve `{"tipo": "texto", "contenido": ...}`.

**Cómo comprobarlo:** pregúntale "Apunta que el lunes tengo dentista" y después "¿Qué tengo el lunes?". En la segunda respuesta debería usar `buscar_notas` y encontrar la nota de la primera. Si el modelo no usa las herramientas, mejora las docstrings del servidor.

> Las APIs reales piden que los mensajes de herramienta tengan un formato concreto (por ejemplo `tool_call_id` en OpenAI). Si la API se queja del formato de los mensajes, adapta cómo los guardas en la lista: el bucle sigue siendo el mismo.

---

## Hito 5 · Robustez
**Lecciones:** 6 (errores), 7 (clases y dataclasses).

**Qué construir:**

- **Reintentos con espera creciente** (en inglés *backoff*) en la llamada al LLM: si falla por la red, espera 1 s, luego 2 s, luego 4 s... antes de rendirte.
- `max_pasos` y errores de herramientas devueltos al modelo (ya lo tienes de la lección 13: compruébalo).
- Una `dataclass` en `config.py` con la configuración: nombre del modelo, temperatura, ruta de la base de datos, `max_pasos`.

**Cómo comprobarlo:** desconecta internet (o pon una URL incorrecta) y comprueba que el agente reintenta y luego muestra un mensaje claro en vez de un error feo. Pide borrar una nota con un id que no existe y comprueba que el agente lo explica con normalidad.

---

## Hito 6 · Mejoras (elige las que te apetezcan)
- Conectar además un servidor MCP externo (ficheros, GitHub, fetch) y juntar sus herramientas con las tuyas.
- Añadir un resource `notas://todas` que devuelva todas las notas.
- Guardar el historial de la conversación en la base de datos.
- Escribir tests propios con `pytest` (`pip install pytest`): ficheros `test_*.py` con funciones `test_...` que usan `assert`, igual que los `tests.py` del curso. Ejecútalos con `python -m pytest`.
- Mostrar la respuesta poco a poco mientras llega (*streaming*) y registrar lo que pasa con el módulo `logging`.
- Conectar tu `servidor_notas.py` a VS Code o Claude Desktop con el JSON de la lección 14, y usar tus notas desde allí.

---

## Errores típicos del proyecto
| Lo que ves | Qué significa |
|------------|---------------|
| `ModuleNotFoundError: No module named 'mcp'` | Estás ejecutando con un Python sin la librería. Usa el del `.venv` y `command=sys.executable` en el cliente. |
| `McpError: Connection closed` | El servidor se cae al arrancar. Ejecútalo a mano (`python servidor_notas.py`) para ver el error real. |
| `Failed to parse JSONRPC message from server` | Hay un `print()` en el servidor. Quítalo o mándalo a `sys.stderr`. |
| `sqlite3.OperationalError: no such table: notas` | No se ha creado la tabla, o el servidor está usando otro `notas.db` (ruta relativa). Usa una ruta absoluta y crea la tabla al arrancar. |
| `AttributeError: 'coroutine' object has no attribute ...` | Falta un `await`. |
| `TypeError: string indices must be integers` al leer los argumentos del LLM | Los argumentos llegaron como texto JSON: conviértelos con `json.loads`. |
| `RuntimeError: Se superó el máximo de pasos` | El modelo no termina: revisa que añades los mensajes `"tool"` al historial y que las docstrings son claras. |
| Error 401 de la API | La clave de API no se está leyendo bien desde `.env`, o es incorrecta. |

---

## Tu proyecto, hito a hito
Como esta lección no tiene ejercicio, aquí tienes la lista de control. Ve marcando cada punto cuando lo compruebes:

1. **Hito 1:** puedo crear, buscar y borrar notas llamando a las funciones del servidor desde Python, y `list_tools()` muestra las tres tools con su descripción.
2. **Hito 2:** `cliente.py` lanza el servidor, obtiene los tres esquemas y llama a `buscar_notas` por MCP.
3. **Hito 3:** el agente con el modelo falso crea una nota de verdad en `notas.db` y devuelve la respuesta final.
4. **Hito 4:** con un LLM real, el agente decide solo qué herramienta usar a partir de una frase normal.
5. **Hito 5:** el agente sobrevive a errores de red, a herramientas que fallan y a modelos que no terminan.
6. **Hito 6:** he añadido al menos una mejora.

Cuando tengas los cinco primeros, habrás construido, entendiendo cada línea, lo mismo que hacen por dentro las herramientas de agentes profesionales.

---

## Después, para seguir creciendo
- SDKs oficiales: `openai`, `anthropic`. Frameworks de agentes: OpenAI Agents SDK, LangGraph, Microsoft Agent Framework, Pydantic AI. Ahora entenderás qué hacen por dentro: es el bucle de la lección 13.
- **Pydantic** para salidas estructuradas; **SQLAlchemy** o **psycopg** para PostgreSQL; **FastAPI** para exponer tu agente como una API web.
- **RAG** (*Retrieval-Augmented Generation*, "generación aumentada con búsqueda"): darle al modelo trozos relevantes de tus documentos. Se hace con *embeddings* (listas de números que representan el significado de un texto) y una base de datos vectorial (pgvector, Chroma). Ya sabes trocear texto (lección 4).
- Evaluación y trazabilidad de agentes: medir si responden bien y registrar cada paso.

¡Enhorabuena! Ahora cada línea de código de un proyecto de agentes te resultará legible.
