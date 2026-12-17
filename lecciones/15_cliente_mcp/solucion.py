import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def _parametros(ruta_servidor: str) -> StdioServerParameters:
    return StdioServerParameters(command=sys.executable, args=[ruta_servidor])


async def listar_herramientas(ruta_servidor: str) -> list[str]:
    async with stdio_client(_parametros(ruta_servidor)) as (leer, escribir):
        async with ClientSession(leer, escribir) as sesion:
            await sesion.initialize()
            resultado = await sesion.list_tools()
            return sorted(t.name for t in resultado.tools)


async def llamar_herramienta(ruta_servidor: str, nombre: str, argumentos: dict) -> str:
    async with stdio_client(_parametros(ruta_servidor)) as (leer, escribir):
        async with ClientSession(leer, escribir) as sesion:
            await sesion.initialize()
            resultado = await sesion.call_tool(nombre, argumentos)
            return resultado.content[0].text


async def obtener_esquemas(ruta_servidor: str) -> list[dict]:
    async with stdio_client(_parametros(ruta_servidor)) as (leer, escribir):
        async with ClientSession(leer, escribir) as sesion:
            await sesion.initialize()
            resultado = await sesion.list_tools()
            return [
                {"name": t.name, "description": t.description, "parameters": t.inputSchema}
                for t in resultado.tools
            ]
