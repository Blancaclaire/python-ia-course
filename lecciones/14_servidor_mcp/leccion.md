# Lección 14 · Tu primer servidor MCP

## Qué vas a aprender
Hasta ahora tus herramientas eran funciones que vivían **dentro** de tu propio programa. En esta lección aprenderás a ponerlas en un programa aparte, un **servidor MCP**, para que **cualquier** aplicación de IA (VS Code con Copilot, Claude Desktop, tus propios agentes...) pueda usarlas. Al terminar sabrás:

- Qué es MCP y qué problema resuelve.
- Qué son el **host**, el **cliente** y el **servidor**.
- Las tres cosas que puede ofrecer un servidor: **tools**, **resources** y **prompts**.
- Qué es el transporte **stdio**.
- Cómo `FastMCP` convierte tus funciones (con sus type hints y docstrings) en herramientas.
- Cómo arrancar el servidor y conectarlo a VS Code o Claude Desktop.

La buena noticia: vas a escribir muy poco código, porque casi todo se apoya en cosas que ya sabes (funciones, type hints, docstrings, decoradores y esquemas).

---

## El problema que resuelve MCP
Imagina que has escrito una herramienta genial, `buscar_cliente(nombre)`. Quieres usarla desde VS Code, desde Claude Desktop y desde tu propio agente. Sin un estándar, cada aplicación tendría su propia forma de "enchufar" herramientas, y tendrías que programar tres integraciones distintas. Si hay 10 aplicaciones y 50 herramientas, salen cientos de integraciones.

Es lo mismo que pasaba antes con los cargadores de móvil: cada marca tenía el suyo. Luego llegó **USB-C**: un único conector, y cualquier cargador sirve para cualquier aparato.

**MCP (Model Context Protocol)** es el "USB-C de las herramientas de IA". Es un **protocolo**: un conjunto de reglas que dicen exactamente cómo se piden y se responden las cosas (qué mensajes se envían, con qué formato y en qué orden). Si tu herramienta "habla MCP", funciona en **cualquier** aplicación que también hable MCP, sin tocar nada.

```
 SIN MCP                                CON MCP
 VS Code   ──integración A──► tool       VS Code  ─┐
 Claude    ──integración B──► tool       Claude   ─┼──MCP──► servidor MCP (tus tools)
 Tu agente ──integración C──► tool       Tu agente─┘
```

---

## Host, cliente y servidor
En MCP hay tres papeles. Conviene tenerlos claros porque aparecerán en toda la documentación:

| Papel | Qué es | Ejemplo |
|-------|--------|---------|
| **Host** (anfitrión) | La aplicación que usa la persona y que contiene el modelo de IA. | VS Code, Claude Desktop, tu agente de la lección 16. |
| **Cliente** | La pieza de código, dentro del host, que se conecta a **un** servidor y habla MCP con él. Un host puede tener varios clientes, uno por servidor. | La clase `ClientSession` (lección 15). |
| **Servidor** | El programa que **ofrece** herramientas y datos. Espera peticiones y las responde. | El script que vas a escribir hoy. |

```
 ┌──────────────── HOST (p. ej. VS Code) ────────────────┐
 │  modelo de IA                                         │
 │  cliente MCP 1 ◄─────────MCP─────────► servidor "notas" (tu script)
 │  cliente MCP 2 ◄─────────MCP─────────► servidor "github"
 └───────────────────────────────────────────────────────┘
```

En esta lección escribes el **servidor**. En la 15, el **cliente**.

---

## Las tres primitivas: tools, resources y prompts
Una **primitiva** es una de las piezas básicas que define el protocolo. Un servidor MCP puede ofrecer tres tipos. La diferencia principal es **quién decide usarla**:

| Primitiva | Quién decide usarla | Para qué sirve | Ejemplo |
|-----------|---------------------|----------------|---------|
| **Tool** (herramienta) | el **modelo** | Hacer algo o calcular algo: una función con argumentos. | `sumar(a, b)`, `buscar_cliente(nombre)` |
| **Resource** (recurso) | la **aplicación** | Ofrecer datos para leer, identificados por una dirección. | `config://version`, `notas://todas` |
| **Prompt** (plantilla) | el **usuario** | Plantillas de texto reutilizables que el usuario elige de un menú. | "Resume este documento en 3 puntos" |

- **Tools**: son lo que ya conoces de la lección 12. El modelo lee su nombre, descripción y esquema y decide cuándo llamarlas.
- **Resources**: se parecen a ficheros de solo lectura. Cada uno tiene una **URI**, que es una dirección con la forma `esquema://ruta`, igual que `https://...` en la web. Tú eliges el esquema: `config://version`, `notas://todas`, `file:///C:/datos.txt`...
- **Prompts**: son textos preparados con huecos. Los verás poco en este curso, pero es bueno saber que existen.

En el ejercicio usarás **tools** y un **resource**.

---

## Cómo viajan los mensajes: el transporte stdio
El **transporte** es el "cable" por el que viajan los mensajes entre cliente y servidor. MCP tiene dos:

- **stdio**: el cliente **lanza tu script como un proceso hijo** y hablan por la entrada y salida estándar. Es lo más habitual cuando todo está en tu ordenador.
- **HTTP**: el servidor está en otra máquina (en internet o en tu empresa) y se habla por la red.

Algunas definiciones:

- Un **proceso** es un programa en ejecución. Cuando haces `python mi_script.py`, se crea un proceso.
- Un **proceso hijo** (o subproceso) es un proceso que lanza otro programa. Aquí, el host lanza tu servidor.
- **stdin** (entrada estándar) es por donde un programa *recibe* texto; normalmente es el teclado. **stdout** (salida estándar) es por donde *escribe* texto; normalmente la pantalla. Es donde escribe `print()`. **stderr** (salida de errores) es un segundo canal de salida, pensado para errores y avisos.

Con stdio, el cliente **escribe** las peticiones en el stdin de tu servidor y **lee** las respuestas de su stdout. Los mensajes son JSON siguiendo un formato llamado **JSON-RPC**, que no es más que JSON con unas claves fijas (`jsonrpc`, `id`, `method`, `params`, `result`). Por ejemplo, cuando el cliente quiere llamar a `sumar`, por el "cable" viaja algo así:

```json
{"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "sumar", "arguments": {"a": 2, "b": 3}}}
```

y tu servidor contesta:

```json
{"jsonrpc": "2.0", "id": 3, "result": {"content": [{"type": "text", "text": "5"}], "isError": false}}
```

**No tienes que escribir nada de esto**: la librería lo hace por ti. Pero entenderlo te explica el error más típico de esta lección: como stdout es el cable de los mensajes, **si haces `print()` en el servidor, metes basura en el cable** y el cliente recibe algo que no es JSON. Para depurar, escribe en stderr: `print("mensaje", file=sys.stderr)`.

---

## FastMCP: un servidor en pocas líneas
**FastMCP** es una clase de la librería `mcp` que hace todo el trabajo pesado: lee las peticiones JSON-RPC, busca tu función, comprueba los argumentos, la ejecuta y devuelve el resultado con el formato correcto. Tú solo escribes funciones normales.

```python
from mcp.server.fastmcp import FastMCP   # importamos la clase

mcp = FastMCP("calculadora")             # creamos el servidor (un objeto) y le damos un nombre

@mcp.tool()                              # decorador (lección 8): REGISTRA la función como tool
def restar(a: int, b: int) -> int:       # type hints (lección 4): generan el esquema (lección 12)
    """Resta b de a."""                  # docstring: la descripción que lee el modelo
    return a - b

@mcp.resource("info://autor")            # un recurso identificado por una URI
def autor() -> str:
    """Quién mantiene este servidor."""
    return "Ana"

if __name__ == "__main__":               # lección 5: solo si ejecutas el fichero directamente
    mcp.run()                            # arranca por stdio y espera peticiones
```

Vamos línea por línea:

1. `FastMCP("calculadora")` crea un **objeto servidor** (lección 7) y lo guarda en la variable `mcp`. El nombre es el que verán los clientes.
2. `@mcp.tool()` es un **decorador** (lección 8). Fíjate en los paréntesis: `mcp.tool()` es una función que *devuelve* el decorador. Lo que hace es apuntar tu función en la lista de herramientas del servidor. La función sigue siendo una función normal: `restar(5, 2)` -> `3`.
3. Los **type hints** (`a: int`, `-> int`) le dicen a FastMCP de qué tipo es cada argumento.
4. La **docstring** se convierte en la descripción de la herramienta.
5. `@mcp.resource("info://autor")` registra un recurso: cuando alguien lea la URI `info://autor`, se ejecuta `autor()` y se devuelve `"Ana"`.
6. `mcp.run()` arranca el servidor por stdio. Se queda esperando peticiones para siempre (hasta que el cliente lo cierre).

Por eso, en las lecciones anteriores aprendimos decoradores, type hints, docstrings, `if __name__ == "__main__"` y esquemas: un servidor MCP es justamente la suma de todo eso.

---

## Qué hace FastMCP con tus type hints y docstrings
En la lección 12 escribiste a mano `esquema_de_funcion`, que miraba los type hints y la docstring de una función y generaba un esquema JSON. **FastMCP hace exactamente eso, automáticamente**, por cada `@mcp.tool()`.

Para esta función:

```python
@mcp.tool()
def repetir(texto: str, veces: int = 2) -> str:
    """Repite un texto varias veces."""
    return texto * veces
```

FastMCP genera esta descripción, que es la que verá el modelo:

```python
# nombre:       "repetir"                       <- el nombre de la función
# descripción:  "Repite un texto varias veces." <- la docstring
# inputSchema:
{
    "type": "object",
    "properties": {
        "texto": {"title": "Texto", "type": "string"},
        "veces": {"title": "Veces", "type": "integer", "default": 2},
    },
    "required": ["texto"],      # 'veces' tiene valor por defecto -> es opcional
}
```

Fíjate en tres cosas:

- `str` se convierte en `"string"`, `int` en `"integer"`, `bool` en `"boolean"`, `float` en `"number"`. Igual que en la lección 12.
- Un parámetro **con valor por defecto** (`veces: int = 2`) **no** aparece en `required`: es opcional.
- Si no pones docstring, la descripción queda vacía y el modelo no sabrá para qué sirve la herramienta. Si no pones type hints, FastMCP lo trata todo como texto (`"string"`).

FastMCP también **valida** los argumentos: si un cliente envía `{"texto": "hola", "veces": "muchas"}`, no ejecuta tu función y devuelve un error explicando que `veces` debía ser un entero.

### Qué devuelve una tool
Tu función devuelve un valor normal de Python (`int`, `str`, `list`, `dict`...). FastMCP lo convierte en **texto** para enviarlo por el cable. Por eso, cuando un cliente llama a `sumar(2, 3)`, lo que recibe es el texto `"5"`, no el número `5`. Lo verás en la lección 15.

---

## Probar el servidor desde Python (como hace el corrector)
No necesitas ningún programa externo para probar tus herramientas. El objeto `mcp` tiene métodos **asíncronos** (lección 9) para consultarlo directamente. Así es justo como lo comprueban los tests:

```python
import asyncio
from ejemplo import mcp       # suponiendo que tu servidor está en ejemplo.py

async def probar():
    herramientas = await mcp.list_tools()
    print([t.name for t in herramientas])            # -> ['restar']
    print(herramientas[0].description)               # -> Resta b de a.
    print(herramientas[0].inputSchema["required"])   # -> ['a', 'b']

    recursos = await mcp.list_resources()
    print([str(r.uri) for r in recursos])            # -> ['info://autor']

asyncio.run(probar())
```

Los tests de esta lección también llaman a `await mcp.call_tool("sumar", {"a": 2, "b": 3})` y comprueban que el texto devuelto sea `"5"`, y leen tu recurso con `await mcp.read_resource("config://version")`.

---

## Arrancar el servidor y conectarlo a una aplicación
### Ejecutarlo a mano
Si haces `python ejercicio.py` en la terminal, parecerá que **no pasa nada** y que se ha quedado colgado. ¡Es normal! El servidor está esperando mensajes JSON-RPC por stdin. Pulsa `Ctrl+C` para salir. Un servidor stdio no está pensado para usarlo tú a mano, sino para que lo lance un cliente.

### Con el Inspector de MCP
El **Inspector** es una página web oficial para probar servidores MCP a mano: ves las tools, rellenas argumentos y pulsas un botón. Necesita Node.js instalado (el comando `npx` viene con él):

```
npx @modelcontextprotocol/inspector .venv\Scripts\python lecciones\14_servidor_mcp\ejercicio.py
```

### Desde VS Code (Copilot en modo agente)
Crea en tu proyecto el fichero `.vscode\mcp.json`. Usa **rutas absolutas** (completas, desde `C:\`) y escribe cada `\` como `\\`, porque en JSON la barra invertida se tiene que duplicar:

```json
{
  "servers": {
    "notas": {
      "type": "stdio",
      "command": "C:\\Users\\tu_usuario\\aprende-python-ia\\.venv\\Scripts\\python.exe",
      "args": ["C:\\Users\\tu_usuario\\aprende-python-ia\\lecciones\\14_servidor_mcp\\ejercicio.py"]
    }
  }
}
```

- `command` es el programa que se ejecuta: el Python de tu entorno virtual (el que tiene `mcp` instalado).
- `args` es la lista de argumentos: la ruta a tu servidor.

VS Code lanzará ese comando como proceso hijo y Copilot podrá usar `sumar` y `saludar`.

### Desde Claude Desktop
Es casi igual, pero el fichero se llama `claude_desktop_config.json` (en Windows está en `%APPDATA%\Claude\`) y la clave principal es `mcpServers`:

```json
{
  "mcpServers": {
    "notas": {
      "command": "C:\\Users\\tu_usuario\\aprende-python-ia\\.venv\\Scripts\\python.exe",
      "args": ["C:\\Users\\tu_usuario\\aprende-python-ia\\lecciones\\14_servidor_mcp\\ejercicio.py"]
    }
  }
}
```

Reinicia Claude Desktop después de guardar el fichero.

### Desde tu propio código
Con el cliente que escribirás en la lección 15.

---

## Buenas prácticas para tools
- **Nombres y docstrings claros**: el modelo elige la herramienta *solo* leyendo eso. "Busca clientes por nombre y devuelve su email" es mucho mejor que "busca".
- **Type hints siempre**: sin ellos el esquema no sabe los tipos.
- **Devuelve datos simples** (`str`, `int`, `dict`, `list`).
- **Una tool, una tarea.** Mejor `crear_nota` y `borrar_nota` que una `gestionar_nota(accion, ...)`.
- **Valida las entradas** y atrapa los errores para devolver mensajes útiles.
- **Nunca** ejecutes código ni SQL que te llegue tal cual del modelo sin límites: un servidor MCP corre en tu máquina con tus permisos.
- **Nada de `print()` normal** en servidores stdio. Para depurar: `print("...", file=sys.stderr)` (con `import sys`).

> Nota de versión: este curso usa `mcp<2` (módulo `mcp.server.fastmcp`). En mcp 2.x la clase se llama `MCPServer`; los conceptos son idénticos.

---

## Errores típicos
| Lo que ves | Qué significa |
|------------|---------------|
| `ModuleNotFoundError: No module named 'mcp'` | Estás usando un Python que no tiene la librería instalada. Usa el del entorno virtual: `.venv\Scripts\python`. En las configuraciones JSON pon la ruta completa a `.venv\Scripts\python.exe`, no solo `python`. |
| `AttributeError: 'NoneType' object has no attribute 'tool'` | Sigues teniendo `mcp = None`. Primero hay que crear el servidor con `FastMCP(...)`. |
| `NameError: name 'mcp' is not defined` | Usas `@mcp.tool()` en una línea **anterior** a la que crea `mcp`. El servidor se crea arriba del todo. |
| `TypeError: The @tool decorator was used incorrectly. Did you forget to call it? Use @tool() instead of @tool` | Has escrito `@mcp.tool` sin paréntesis. Tiene que ser `@mcp.tool()`. |
| `Failed to parse JSONRPC message from server ... Invalid JSON: expected value at line 1 column 1 ... input_value='depurando 1'` | (Lo ve el cliente.) Tu servidor ha hecho `print()` por stdout y ha metido texto que no es JSON en el canal del protocolo. Quita el `print` o usa `file=sys.stderr`. |
| `sumar necesita docstring (el modelo lo lee)` | Mensaje del test: te falta la docstring (el texto entre `"""` justo debajo del `def`). |
| `formal debe ser opcional; required = ['nombre', 'formal']` | Mensaje del test: falta el valor por defecto. Tiene que ser `formal: bool = False`. |
| `herramientas registradas: ['sumar']` | Mensaje del test: alguna función no tiene `@mcp.tool()` encima (o tiene otro nombre). |
| Al ejecutar `python ejercicio.py` "no pasa nada" | No es un error: el servidor espera mensajes por stdin. Sal con `Ctrl+C`. |
| VS Code o el Inspector dicen `spawn python ENOENT` o "Server disconnected" | No encuentran el programa de `command` o el servidor se cerró al arrancar (por ejemplo, por un error de Python). Usa rutas absolutas y prueba primero a ejecutar ese mismo comando en la terminal. |

---

## Tu ejercicio, paso a paso
Abre `ejercicio.py`. Vas a crear un servidor llamado `"notas"` con dos tools y un resource. Los ejemplos son **parecidos pero diferentes**: cambia lo necesario.

### Tarea 1 · Crear el servidor
**Qué pide:** sustituir `mcp = None` por un servidor FastMCP cuyo nombre sea `"notas"`.

**Concepto:** crear un objeto a partir de una clase (lección 7): `NombreDeClase("argumento")`.

**Ejemplo parecido:**

```python
servidor_tiempo = FastMCP("meteo")    # un servidor llamado "meteo"
```

En tu caso la variable debe llamarse exactamente `mcp` (los tests la buscan por ese nombre).

### Tarea 2 · Tool `sumar`
**Qué pide:** una función `sumar(a: int, b: int) -> int` que devuelva la suma, con una docstring (por ejemplo `"Suma dos números enteros."`) y con `@mcp.tool()` justo encima del `def`.

**Concepto:** decorador + type hints + docstring. Prueba esperada: `sumar(2, 3)` -> `5`, y por MCP el texto `"5"`.

**Ejemplo parecido:**

```python
@servidor_tiempo.tool()
def convertir_a_fahrenheit(celsius: float) -> float:
    """Convierte grados Celsius a Fahrenheit."""
    return celsius * 9 / 5 + 32
```

### Tarea 3 · Tool `saludar` con un parámetro opcional
**Qué pide:** `saludar(nombre: str, formal: bool = False) -> str`, con docstring y `@mcp.tool()`.

- `saludar("Ana")` -> `"Hola, Ana"`
- `saludar("Ana", formal=True)` -> `"Buenos días, Ana"`

**Concepto:** parámetro con valor por defecto (lección 4), que FastMCP marca como **opcional** en el esquema; `if/else` (lección 3) y f-strings (lección 1). El test comprueba que en el esquema `required` sea solo `["nombre"]` y que `formal` sea de tipo `"boolean"`.

**Ejemplo parecido:**

```python
@servidor_tiempo.tool()
def describir(temperatura: int, detallado: bool = False) -> str:
    """Describe una temperatura con palabras."""
    if detallado:
        return f"Hace {temperatura} grados centígrados"
    return f"{temperatura}º"

describir(20)                    # -> '20º'
describir(20, detallado=True)    # -> 'Hace 20 grados centígrados'
```

Ojo con los textos exactos: coma, espacio y mayúsculas como en el enunciado.

### Tarea 4 · Resource `config://version`
**Qué pide:** una función `version() -> str` que devuelva el texto `"1.0"`, decorada con `@mcp.resource("config://version")`.

**Concepto:** un recurso es un dato de solo lectura con una URI. El decorador recibe la URI entre comillas. La función no tiene parámetros.

**Ejemplo parecido:**

```python
@servidor_tiempo.resource("meteo://ciudad")
def ciudad() -> str:
    """Ciudad configurada."""
    return "Bilbao"
```

Fíjate en que el valor es el **texto** `"1.0"` (con comillas), no el número `1.0`.

### Cómo comprobarlo
Ejecuta `python aprender.py comprobar 14`. Los tests miran: que existan exactamente las tools `sumar` y `saludar`, que tengan descripción, que `formal` sea opcional y booleano, que las tools devuelvan `"5"`, `"Hola, Ana"` y `"Buenos días, Ana"`, y que el recurso `config://version` devuelva `"1.0"`. Cuando pase, prueba a conectarlo a VS Code con el `mcp.json` de arriba y pídele a Copilot "suma 40 y 2 con la herramienta".
