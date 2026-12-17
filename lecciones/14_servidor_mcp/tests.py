PISTAS = [
    "Tarea 1: crea el servidor en la línea de `mcp = None`: mcp = FastMCP(\"notas\")  (FastMCP sin comillas porque es la clase; \"notas\" con comillas porque es un texto).",
    "Tarea 2: una tool es una función normal con @mcp.tool() en la línea de justo encima. Escribe `def sumar(a: int, b: int) -> int:`, debajo la docstring entre triples comillas y luego return a + b.",
    "Si el test dice que falta la descripción: la docstring tiene que ser la PRIMERA línea dentro de la función, por ejemplo \"\"\"Suma dos números enteros.\"\"\"",
    "Tarea 3: la firma exacta es `def saludar(nombre: str, formal: bool = False) -> str:`. El `= False` es lo que la hace opcional en el esquema.",
    "Dentro de saludar: if formal: return f\"Buenos días, {nombre}\"  y debajo (fuera del if): return f\"Hola, {nombre}\". Cuidado con la coma y el espacio.",
    "Tarea 4: @mcp.resource(\"config://version\") en la línea de encima de `def version() -> str:` y dentro return \"1.0\" (texto, con comillas).",
]


def _texto(resultado) -> str:
    contenido = resultado[0] if isinstance(resultado, tuple) else resultado
    return contenido[0].text


async def test_herramientas_registradas(ej):
    assert ej.mcp is not None, "crea el servidor: mcp = FastMCP(\"notas\")"
    herramientas = {t.name: t for t in await ej.mcp.list_tools()}
    assert set(herramientas) == {"sumar", "saludar"}, f"herramientas registradas: {sorted(herramientas)}"


async def test_esquemas_y_descripciones(ej):
    herramientas = {t.name: t for t in await ej.mcp.list_tools()}
    assert herramientas["sumar"].description, "sumar necesita docstring (el modelo lo lee)"
    assert herramientas["saludar"].description, "saludar necesita docstring"
    esquema = herramientas["saludar"].inputSchema
    assert esquema["required"] == ["nombre"], f"`formal` debe ser opcional; required = {esquema.get('required')}"
    assert esquema["properties"]["formal"]["type"] == "boolean"


async def test_sumar(ej):
    assert _texto(await ej.mcp.call_tool("sumar", {"a": 2, "b": 3})) == "5"


async def test_saludar(ej):
    assert _texto(await ej.mcp.call_tool("saludar", {"nombre": "Ana"})) == "Hola, Ana"
    assert _texto(await ej.mcp.call_tool("saludar", {"nombre": "Ana", "formal": True})) == "Buenos días, Ana"


async def test_recurso_version(ej):
    recursos = [str(r.uri) for r in await ej.mcp.list_resources()]
    assert "config://version" in recursos, f"recursos: {recursos}"
    contenido = list(await ej.mcp.read_resource("config://version"))
    assert contenido[0].content == "1.0"
