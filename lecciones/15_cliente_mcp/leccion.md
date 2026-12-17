# Lección 15 · Cliente MCP: conectar con servidores externos

## Qué vas a aprender
En la lección 14 construiste un **servidor** MCP: un programa que ofrece herramientas. Pero un servidor solo no hace nada: alguien tiene que conectarse a él, preguntarle qué herramientas tiene y llamarlas. Ese "alguien" es el **cliente**, y es lo que vas a programar hoy. Al terminar sabrás:

- Cómo tu programa **lanza un servidor como subproceso** y habla con él.
- Qué es una **sesión** y por qué hay que llamar a `initialize()`.
- Cómo **descubrir** las herramientas (`list_tools`), **usarlas** (`call_tool`) y **leer recursos** (`read_resource`).
- Por qué todo va dentro de `async with` y con `await`.
- Cómo enchufar las herramientas de cualquier servidor MCP a tu bucle de agente de la lección 13.

Esto es lo que hacen por dentro VS Code o Claude Desktop cuando usan un servidor MCP. Cuando lo entiendas, podrás conectar tus agentes a servidores de GitHub, bases de datos, ficheros, Slack...

---

## Vocabulario nuevo
| Palabra | Qué significa |
|---------|---------------|
| **Cliente MCP** | El código que se conecta a un servidor MCP, le pide la lista de herramientas y las llama. |
| **Subproceso** (proceso hijo) | Otro programa que tu programa arranca y controla. Aquí, el servidor. |
| **Flujo** (stream) | Un "tubo" por el que pasan datos poco a poco. Habrá uno para leer lo que dice el servidor y otro para escribirle. |
| **Sesión** | Una conversación abierta entre cliente y servidor, con su principio y su final. |
| **Handshake** (apretón de manos) | El primer intercambio de mensajes, en el que cliente y servidor se presentan y acuerdan versión y capacidades. |
| **Context manager** (gestor de contexto) | Un objeto que se usa con `with` (o `async with`) y que se encarga de abrir algo al entrar en el bloque y de cerrarlo **siempre** al salir, aunque haya errores. |
| **Corrutina** | Lo que devuelve una función `async` cuando la llamas *sin* `await`: una tarea "pendiente" que todavía no se ha ejecutado (lección 9). |

---

## La arquitectura
```
 TU PROGRAMA (cliente)                               PROCESO HIJO (servidor)
 ┌───────────────────────────┐                      ┌───────────────────────────┐
 │ StdioServerParameters     │  1. lanza el proceso │ python servidor_demo.py   │
 │ stdio_client(...)  ───────┼─────────────────────►│                           │
 │ ClientSession(...)        │  2. JSON-RPC por     │ FastMCP("demo")           │
 │   initialize()   ◄────────┼──── stdin / stdout ──┼─►  multiplicar, eco       │
 │   list_tools()            │                      │                           │
 │   call_tool(...)          │  3. al salir del     │                           │
 │                           │     async with, se   │  (el proceso termina)     │
 └───────────────────────────┘     cierra todo      └───────────────────────────┘
```

Son tres capas, cada una dentro de la anterior:

1. **Qué programa lanzar** (`StdioServerParameters`).
2. **El transporte**: lanzar ese programa y conectar los tubos (`stdio_client`).
3. **La sesión MCP** que habla el protocolo por esos tubos (`ClientSession`).

Vamos con cada una.

---

## Paso 1 · Decir qué servidor lanzar: `StdioServerParameters`
Es un objeto que solo *describe* el comando que hay que ejecutar. Todavía no lanza nada.

```python
import sys
from mcp import StdioServerParameters

params = StdioServerParameters(command=sys.executable, args=["servidor_demo.py"])
```

- `command` es el programa que se ejecuta.
- `args` es una **lista** con sus argumentos. Es como escribir en la terminal `programa arg1 arg2`.
- Opcionalmente, `env={"CLAVE": "valor"}` para pasarle variables de entorno (por ejemplo un token).

¿Y qué es `sys.executable`? Es la ruta completa del Python que está ejecutando **tu** programa en este momento:

```python
import sys
sys.executable   # -> 'C:\\Users\\tu_usuario\\aprende-python-ia\\.venv\\Scripts\\python.exe'
```

Es importante usarlo en vez de escribir `"python"` a secas: así el servidor se ejecuta con **el mismo Python y el mismo entorno virtual** que tu cliente, el que tiene `mcp` instalado. Con `"python"` a secas Windows podría encontrar otro Python distinto, sin la librería.

---

## Paso 2 · Lanzar el proceso: `stdio_client`
`stdio_client(params)` arranca el subproceso y te da **dos flujos**: uno para leer lo que el servidor escribe en su stdout y otro para escribir en su stdin. Es un context manager asíncrono, así que se usa con `async with`:

```python
from mcp.client.stdio import stdio_client

async with stdio_client(params) as (leer, escribir):
    ...   # aquí dentro el servidor está vivo
# aquí fuera el servidor ya se ha cerrado
```

`as (leer, escribir)` **desempaqueta** una tupla de dos elementos en dos variables, igual que `a, b = (1, 2)` (lección 2). Los nombres los eliges tú.

---

## Paso 3 · Abrir la sesión: `ClientSession` e `initialize()`
Con los dos flujos creas una sesión, también con `async with`. Y lo **primero** que hay que hacer siempre es el apretón de manos, `initialize()`:

```python
from mcp import ClientSession

async with ClientSession(leer, escribir) as sesion:
    info = await sesion.initialize()
    info.serverInfo.name      # -> 'demo'     (el nombre que se puso en FastMCP("demo"))
```

Durante `initialize()` el cliente dice "hola, soy un cliente MCP, hablo esta versión del protocolo" y el servidor responde "hola, soy `demo`, y ofrezco herramientas". Hasta que no se completa, el servidor no acepta otras peticiones. **Sin `initialize()` no funciona nada más.**

---

## `async with` y `await`: por qué aparecen por todas partes
Hablar con otro proceso es **lento** comparado con ejecutar una línea de Python: hay que enviar un mensaje y esperar la respuesta. Por eso la librería es **asíncrona** (lección 9): mientras se espera, Python puede hacer otras cosas.

Las reglas son tres:

- Todos los métodos de la sesión (`initialize`, `list_tools`, `call_tool`, `read_resource`...) son `async`: hay que llamarlos con `await` delante.
- `await` y `async with` solo pueden escribirse **dentro de una función `async def`**.
- Para ejecutar la función principal desde un script normal se usa `asyncio.run(main())`.

¿Por qué `async with` y no abrir y cerrar a mano? Por lo mismo que `with open(...)` en la lección 5: garantiza que, al salir del bloque, se cierra la sesión y **se termina el subproceso**, aunque haya habido un error. Si no, podrías dejar servidores "zombis" funcionando.

Consecuencia importante: **todo lo que use la sesión tiene que estar DENTRO del bloque** (con más sangría). Si intentas usar `sesion` después de salir, obtendrás un error `ClosedResourceError`, porque el servidor ya está cerrado. Por eso el `return` se hace desde dentro del bloque.

---

## Descubrir herramientas: `list_tools()`
```python
resultado = await sesion.list_tools()
```

`resultado` **no es una lista**: es un objeto `ListToolsResult`, y la lista está en su atributo `.tools`. Cada elemento es un objeto `Tool` con tres atributos que te interesan:

```python
for t in resultado.tools:
    print(t.name, "-", t.description)
# -> multiplicar - Multiplica dos números enteros.
# -> eco - Devuelve el mismo texto recibido.

herramienta = resultado.tools[0]
herramienta.name          # -> 'multiplicar'
herramienta.description   # -> 'Multiplica dos números enteros.'
herramienta.inputSchema   # -> {'type': 'object',
                          #     'properties': {'a': {'title': 'A', 'type': 'integer'},
                          #                    'b': {'title': 'B', 'type': 'integer'}},
                          #     'required': ['a', 'b'], ...}
```

¿Te suenan? Son el nombre, la docstring y el esquema que FastMCP generó en el servidor (lección 14). Y son justo lo que en la lección 12 le dabas a un LLM para que supiera qué herramientas tiene.

Recuerda que puedes transformar una lista de objetos con una **comprensión de listas** (lección 3) y ordenarla con `sorted()`:

```python
numeros = [3, 1, 2]
sorted(numeros)                         # -> [1, 2, 3]
[n * 10 for n in numeros]               # -> [30, 10, 20]
sorted(len(p) for p in ["sol", "a"])    # -> [1, 3]
```

---

## Usar una herramienta: `call_tool(nombre, argumentos)`
```python
r = await sesion.call_tool("eco", {"texto": "hola"})
```

- El primer argumento es el **nombre** de la herramienta (texto).
- El segundo es un **diccionario** con los argumentos, igual que los que pide el modelo en la lección 13.

`r` es un objeto `CallToolResult`. Lo importante:

```python
r.content            # -> [TextContent(type='text', text='hola')]   (una LISTA de contenidos)
r.content[0].text    # -> 'hola'
r.isError            # -> False

r2 = await sesion.call_tool("multiplicar", {"a": 6, "b": 7})
r2.content[0].text   # -> '42'      ¡texto, no el número 42!
```

- `content` es una lista porque una herramienta podría devolver varias piezas (texto, imágenes...). Con herramientas sencillas solo hay una, la `[0]`.
- El resultado siempre llega como **texto** (`"42"`), porque viajó por el cable como JSON. Si necesitas el número, conviértelo: `int(r2.content[0].text)` -> `42`.
- Si la herramienta no existe o falla, **no se lanza una excepción**: `isError` vale `True` y el texto explica el problema:

```python
r3 = await sesion.call_tool("volar", {})
r3.isError           # -> True
r3.content[0].text   # -> 'Unknown tool: volar'
```

---

## Leer un recurso: `read_resource(uri)`
Si el servidor ofrece recursos (como el `config://version` de la lección 14), puedes listarlos y leerlos:

```python
recursos = await sesion.list_resources()
[str(x.uri) for x in recursos.resources]      # -> ['config://version']

leido = await sesion.read_resource("config://version")
leido.contents[0].text                        # -> '1.0'
```

Fíjate: en los resultados de tools el atributo es `content`, y en los de recursos es `contents` (en plural). El `servidor_demo.py` de esta lección no tiene recursos; este ejemplo funciona con el servidor de la lección 14.

---

## El programa completo
Juntando todas las piezas:

```python
import asyncio
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    params = StdioServerParameters(command=sys.executable, args=["servidor_demo.py"])
    async with stdio_client(params) as (leer, escribir):           # 1. lanza el proceso
        async with ClientSession(leer, escribir) as sesion:        # 2. abre la sesión
            await sesion.initialize()                              # 3. apretón de manos
            herramientas = await sesion.list_tools()               # 4. descubre
            print(len(herramientas.tools))                         # -> 2
            r = await sesion.call_tool("eco", {"texto": "hola"})   # 5. usa
            print(r.content[0].text)                               # -> hola
    # 6. aquí fuera el servidor ya está cerrado

asyncio.run(main())
```

En el ejercicio, cada función abre y cierra su propia conexión. Es sencillo pero lento (arranca el servidor cada vez). En un agente real abrirías **una** sesión al principio y la usarías durante toda la conversación.

---

## Conectar con servidores de terceros
Lo maravilloso de MCP es que el código del cliente **no cambia**: solo cambian `command` y `args`. Algunos ejemplos reales:

```python
import os

# Servidor oficial de ficheros (necesita Node.js): da acceso a una carpeta
StdioServerParameters(command="npx", args=["-y", "@modelcontextprotocol/server-filesystem", "C:/mis_documentos"])

# Servidor de SQLite (necesita uv instalado)
StdioServerParameters(command="uvx", args=["mcp-server-sqlite", "--db-path", "datos.db"])

# Un servidor empaquetado en Docker, pasándole un token como variable de entorno
StdioServerParameters(command="docker", args=["run", "-i", "--rm", "-e", "TOKEN", "imagen"],
                      env={"TOKEN": os.environ["TOKEN"]})
```

Para servidores remotos por HTTP existe otro transporte: `from mcp.client.streamable_http import streamablehttp_client`. La sesión se usa igual.

> ⚠️ Seguridad: un servidor MCP por stdio es un programa que se ejecuta en tu máquina con tus permisos. Instala solo los que conozcas, limita las carpetas a las que dan acceso y no les pases más secretos de los necesarios.

---

## Cómo encaja con el bucle de agente
Este es el momento en que todo el curso encaja. Tu agente de la lección 13 necesitaba dos cosas: **esquemas** para que el modelo sepa qué herramientas hay, y una forma de **ejecutar** la herramienta que pide. MCP te da las dos:

1. Al empezar: `list_tools()` -> conviertes cada herramienta a un esquema `{"name", "description", "parameters"}` y se lo das al modelo (lección 12).
2. En el bucle: el modelo pide `nombre + argumentos` -> en vez de `herramientas[nombre](**argumentos)`, haces `await sesion.call_tool(nombre, argumentos)`.
3. El texto del resultado vuelve a los mensajes como un mensaje `"tool"` (lección 13).

Como `call_tool` necesita `await`, el bucle del agente pasa a ser una función `async def`. El paso de **Actuar** quedaría más o menos así:

```python
# dentro de un 'async def', con la sesión ya abierta e inicializada
r = await sesion.call_tool(nombre, argumentos)
resultado = r.content[0].text           # siempre texto: listo para el mensaje "tool"
if r.isError:
    resultado = f"error: {resultado}"   # el modelo leerá el error y podrá corregirse
```

Muchas APIs (por ejemplo OpenAI) quieren el esquema envuelto en `{"type": "function", "function": {...}}`. Es solo meter el diccionario dentro de otro:

```python
esquema = {"name": "eco", "description": "Devuelve el mismo texto recibido.", "parameters": {...}}
{"type": "function", "function": esquema}
# -> {'type': 'function', 'function': {'name': 'eco', 'description': '...', 'parameters': {...}}}
```

**Es lo mismo que ya hiciste, pero con herramientas que viven en otro programa**, y que pueden venir de cualquier servidor MCP del mundo.

---

## Errores típicos
| Lo que ves | Qué significa |
|------------|---------------|
| `mcp.shared.exceptions.McpError: Connection closed` | El servidor se cerró nada más arrancar. Casi siempre es una ruta mal escrita (verás también `can't open file ... No such file or directory`) o un error de Python dentro del servidor. Prueba a ejecutar el servidor a mano para ver el error. |
| `ModuleNotFoundError: No module named 'mcp'` | Tu cliente o el servidor se ejecuta con un Python sin la librería. Ejecuta con `.venv\Scripts\python` y usa `command=sys.executable`, no `"python"`. |
| `AttributeError: 'coroutine' object has no attribute 'tools'` | Te falta `await`: has escrito `sesion.list_tools()` en vez de `await sesion.list_tools()`. Sin `await` obtienes la tarea pendiente, no el resultado. |
| `RuntimeWarning: coroutine '...' was never awaited` | Lo mismo: has llamado a una función `async` sin `await`, así que nunca llegó a ejecutarse. |
| `SyntaxError: 'await' outside async function` (o `'async with' outside async function`) | Has usado `await` o `async with` dentro de una función normal. La función tiene que ser `async def`. |
| Te salen cosas raras como `('meta', None)` o `AttributeError: 'tuple' object has no attribute 'name'` | Estás recorriendo el resultado de `list_tools()` directamente. La lista de herramientas está en `.tools`. |
| `ClosedResourceError` | Usas la sesión **fuera** del `async with`: ya está cerrada. Mete ese código (y el `return`) dentro del bloque. |
| El test dice `assert 42 == '42'` o similar | `call_tool` devuelve texto. La función del ejercicio debe devolver `r.content[0].text` tal cual (un `str`). |
| `Failed to parse JSONRPC message from server` | El servidor está haciendo `print()` por stdout y ensucia el canal (lección 14). En el `servidor_demo.py` no pasa; si lo ves con tu propio servidor, quita esos `print`. |
| El programa se queda colgado sin hacer nada | Has olvidado `await sesion.initialize()`, o el servidor está esperando algo. Comprueba que `initialize()` es lo primero dentro de la sesión. |

---

## Tu ejercicio, paso a paso
Abre `ejercicio.py`. Hay tres funciones `async`, y las tres reciben `ruta_servidor`: la ruta al fichero `.py` del servidor (los tests te pasan la de `servidor_demo.py`, que tiene las tools `multiplicar` y `eco`). Las tres siguen el **mismo esqueleto** de cuatro piezas, y solo cambia lo que haces al final:

1. Crear los parámetros con `StdioServerParameters(command=sys.executable, args=[ruta_servidor])`.
2. `async with stdio_client(...) as (leer, escribir):`
3. `async with ClientSession(leer, escribir) as sesion:` y, dentro, `await sesion.initialize()`.
4. La operación propia de cada función, y el `return` **dentro** de los bloques.

Si quieres no repetir el paso 1 tres veces, puedes crear una función auxiliar que devuelva los parámetros. Es opcional.

Los ejemplos de abajo son **parecidos pero diferentes**: usan otros atributos u otros métodos, para que veas la técnica sin darte la solución.

### Tarea 1 · `listar_herramientas(ruta_servidor)`
**Qué pide:** devolver una **lista con los nombres** de las herramientas del servidor, **ordenada alfabéticamente**. Con `servidor_demo.py` el resultado esperado es `["eco", "multiplicar"]`.

**Conceptos:** el esqueleto de arriba, `list_tools()`, el atributo `.tools`, el atributo `.name` de cada herramienta y `sorted()`.

**Ejemplo parecido:** una función que devuelve las **descripciones** en vez de los nombres, sin ordenar (fíjate en dónde está el `return`):

```python
async def descripciones(params):
    async with stdio_client(params) as (leer, escribir):
        async with ClientSession(leer, escribir) as sesion:
            await sesion.initialize()
            res = await sesion.list_tools()
            return [h.description for h in res.tools]

# -> ['Multiplica dos números enteros.', 'Devuelve el mismo texto recibido.']
```

### Tarea 2 · `llamar_herramienta(ruta_servidor, nombre, argumentos)`
**Qué pide:** llamar a la herramienta `nombre` con el diccionario `argumentos` y devolver el **texto** del resultado.

- `llamar_herramienta(ruta, "multiplicar", {"a": 6, "b": 7})` -> `"42"`
- `llamar_herramienta(ruta, "eco", {"texto": "hola"})` -> `"hola"`

**Conceptos:** `call_tool(nombre, argumentos)` y cómo sacar el texto de `CallToolResult` (`.content`, el primer elemento y su `.text`).

**Ejemplo parecido:** leer el texto de un **recurso** (otro método, misma idea de "sacar el texto del primer elemento"):

```python
async def leer_recurso(params, uri):
    async with stdio_client(params) as (leer, escribir):
        async with ClientSession(leer, escribir) as sesion:
            await sesion.initialize()
            leido = await sesion.read_resource(uri)
            return leido.contents[0].text

# con el servidor de la lección 14: leer_recurso(params, "config://version") -> '1.0'
```

Recuerda que el resultado de una tool está en `content` (singular), no en `contents`.

### Tarea 3 · `obtener_esquemas(ruta_servidor)`
**Qué pide:** devolver una lista con **un diccionario por herramienta**, con estas tres claves exactas:

```python
{"name": ..., "description": ..., "parameters": ...}
```

donde los valores son el nombre, la descripción y el `inputSchema` de cada herramienta. Es el formato de la lección 12 que le darías a un LLM. Los tests comprueban, por ejemplo, que la de `multiplicar` tenga la descripción `"Multiplica dos números enteros."` y que `parameters["properties"]["a"]["type"]` sea `"integer"`. No hace falta ordenar.

**Conceptos:** `list_tools()` otra vez, y una comprensión de listas que construye un diccionario por elemento.

**Ejemplo parecido** (sin MCP, con datos inventados): convertir una lista de objetos en una lista de diccionarios con las claves que tú elijas.

```python
class Libro:
    def __init__(self, titulo, autor):
        self.titulo = titulo
        self.autor = autor

libros = [Libro("Niebla", "Unamuno"), Libro("Marianela", "Galdós")]
[{"title": l.titulo, "author": l.autor} for l in libros]
# -> [{'title': 'Niebla', 'author': 'Unamuno'}, {'title': 'Marianela', 'author': 'Galdós'}]
```

Cuidado: las claves del diccionario son `"name"`, `"description"` y `"parameters"`, pero el atributo del esquema en la herramienta se llama `inputSchema`.

### Cómo comprobarlo
Ejecuta `python aprender.py comprobar 15`. Los tests lanzan **de verdad** `servidor_demo.py` como subproceso y se conectan a él con tus funciones, así que tardan un par de segundos. Si ves `Connection closed` o `ModuleNotFoundError`, revisa la sección de errores: casi siempre es el `command` o la ruta.
