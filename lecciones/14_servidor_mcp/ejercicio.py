from mcp.server.fastmcp import FastMCP

# Vas a crear un servidor MCP llamado "notas" con 2 herramientas (tools) y 1 recurso.
# Cada tarea está explicada con ejemplos en "Tu ejercicio, paso a paso" de la lección.
# IMPORTANTE: en un servidor MCP por stdio NO uses print() (ensucia el canal del protocolo).


# TAREA 1. Crea el servidor.
#   Sustituye `None` por un objeto FastMCP cuyo nombre sea el texto "notas".
#   Forma: variable = FastMCP("nombre")
#   La variable TIENE que llamarse `mcp`: los decoradores de abajo (@mcp.tool()) y los
#   tests la usan.
mcp = None


# TAREA 2. Tool `sumar`.
#   - Escribe una función `sumar(a: int, b: int) -> int` que devuelva a + b.
#   - Justo debajo del `def`, una docstring, por ejemplo: """Suma dos números enteros."""
#     (FastMCP la convierte en la descripción que lee el modelo; el test exige que exista).
#   - Justo encima del `def`, el decorador @mcp.tool()   (¡con paréntesis!)
#   Ejemplo: sumar(2, 3) -> 5   (un cliente MCP recibirá el texto "5")


# TAREA 3. Tool `saludar`.
#   - Firma exacta: saludar(nombre: str, formal: bool = False) -> str
#     El `= False` hace que `formal` sea OPCIONAL en el esquema (el test lo comprueba).
#   - Si formal es False -> devuelve "Hola, <nombre>"
#     Si formal es True  -> devuelve "Buenos días, <nombre>"
#     Ejemplos: saludar("Ana")              -> "Hola, Ana"
#               saludar("Ana", formal=True) -> "Buenos días, Ana"
#   - Con docstring (por ejemplo """Saluda a una persona, de forma formal o informal.""")
#     y con @mcp.tool() encima.


# TAREA 4. Resource (recurso) con URI "config://version".
#   - Escribe una función `version() -> str` (sin parámetros) que devuelva el TEXTO "1.0".
#   - Decórala con @mcp.resource("config://version")   (la URI va entre comillas)
#   - Una docstring es opcional pero recomendable.
#   Ejemplo: leer el recurso "config://version" -> "1.0"


# Esto arranca el servidor por stdio SOLO si ejecutas este fichero directamente
# (python ejercicio.py). Se quedará esperando mensajes: es normal, sal con Ctrl+C.
# Los tests no lo ejecutan: importan el fichero y usan el objeto `mcp` directamente.
if __name__ == "__main__":
    mcp.run()
