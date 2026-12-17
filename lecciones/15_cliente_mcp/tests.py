from pathlib import Path

SERVIDOR = str(Path(__file__).parent / "servidor_demo.py")

PISTAS = [
    "Las tres funciones empiezan igual. Primera línea: params = StdioServerParameters(command=sys.executable, args=[ruta_servidor])  (args es una LISTA, por eso los corchetes).",
    "Luego dos bloques, uno dentro del otro: async with stdio_client(params) as (leer, escribir):  y dentro  async with ClientSession(leer, escribir) as sesion:",
    "Lo primero dentro de la sesión, siempre: await sesion.initialize(). Y todo lo demás (incluido el return) va DENTRO de los dos bloques, con su sangría.",
    "listar_herramientas: resultado = await sesion.list_tools(); la lista está en resultado.tools. Devuelve sorted(t.name for t in resultado.tools)",
    "llamar_herramienta: r = await sesion.call_tool(nombre, argumentos); return r.content[0].text  (es texto: \"42\", no 42).",
    "obtener_esquemas: igual que listar, pero devuelve [{\"name\": t.name, \"description\": t.description, \"parameters\": t.inputSchema} for t in resultado.tools]",
    "Si ves `'coroutine' object has no attribute ...` te falta un await. Puedes repetir el bloque `async with` en cada función o crear una función auxiliar que devuelva los params.",
]


async def test_listar_herramientas(ej):
    assert await ej.listar_herramientas(SERVIDOR) == ["eco", "multiplicar"]


async def test_llamar_herramienta(ej):
    assert await ej.llamar_herramienta(SERVIDOR, "multiplicar", {"a": 6, "b": 7}) == "42"
    assert await ej.llamar_herramienta(SERVIDOR, "eco", {"texto": "hola"}) == "hola"


async def test_obtener_esquemas(ej):
    esquemas = {e["name"]: e for e in await ej.obtener_esquemas(SERVIDOR)}
    assert set(esquemas) == {"eco", "multiplicar"}
    assert esquemas["multiplicar"]["description"] == "Multiplica dos números enteros."
    assert esquemas["multiplicar"]["parameters"]["properties"]["a"]["type"] == "integer"
