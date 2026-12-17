import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Las tres funciones siguen el MISMO esqueleto (lo explica la lección, sección "El programa completo"):
#
#   1. params = StdioServerParameters(command=sys.executable, args=[ruta_servidor])
#        -> describe qué lanzar: este mismo Python ejecutando el script del servidor.
#   2. async with stdio_client(params) as (leer, escribir):
#        -> lanza el servidor como subproceso y te da los dos "tubos".
#   3.     async with ClientSession(leer, escribir) as sesion:
#              await sesion.initialize()        <- SIEMPRE lo primero
#   4.         ... la operación de cada función ... y el `return` AQUÍ DENTRO
#
# Recuerda: todos los métodos de `sesion` llevan `await` delante.
# Los tests te pasan la ruta de servidor_demo.py, que tiene dos tools:
#   multiplicar(a: int, b: int) -> int    "Multiplica dos números enteros."
#   eco(texto: str) -> str                "Devuelve el mismo texto recibido."


async def listar_herramientas(ruta_servidor: str) -> list[str]:
    """TAREA 1. Devuelve los NOMBRES de las herramientas del servidor, ordenados alfabéticamente.

    - Entrada: ruta_servidor, la ruta a un script .py de servidor MCP.
    - Salida: una lista de textos. Con servidor_demo.py -> ["eco", "multiplicar"]
    - Cómo: esqueleto 1-2-3 y luego `await sesion.list_tools()`.
      Ojo: lo que devuelve NO es una lista; la lista está en su atributo `.tools`,
      y cada herramienta tiene el atributo `.name`. Ordena con sorted(...).
    """
    ...


async def llamar_herramienta(ruta_servidor: str, nombre: str, argumentos: dict) -> str:
    """TAREA 2. Llama a la herramienta `nombre` con `argumentos` y devuelve el TEXTO del resultado.

    - Entrada: ruta_servidor, el nombre de la tool (str) y sus argumentos (dict).
    - Salida: un str. Ejemplos con servidor_demo.py:
        llamar_herramienta(ruta, "multiplicar", {"a": 6, "b": 7}) -> "42"   (texto, no número)
        llamar_herramienta(ruta, "eco", {"texto": "hola"})        -> "hola"
    - Cómo: esqueleto 1-2-3 y luego resultado = await sesion.call_tool(nombre, argumentos).
      El texto está en resultado.content[0].text  (content es una lista; coge el primero).
    """
    ...


async def obtener_esquemas(ruta_servidor: str) -> list[dict]:
    """TAREA 3. Devuelve una lista con UN dict por herramienta, con estas claves exactas:

        {"name": t.name, "description": t.description, "parameters": t.inputSchema}

    (es el formato de la lección 12, el que le darías a un LLM). No hace falta ordenar.
    - Ejemplo de un elemento con servidor_demo.py:
        {"name": "multiplicar",
         "description": "Multiplica dos números enteros.",
         "parameters": {"type": "object", "properties": {"a": {..., "type": "integer"}, ...}, ...}}
    - Cómo: esqueleto 1-2-3, `await sesion.list_tools()` y una comprensión de listas sobre `.tools`.
    """
    ...
