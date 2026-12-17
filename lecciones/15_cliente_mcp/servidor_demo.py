from mcp.server.fastmcp import FastMCP

mcp = FastMCP("demo")


@mcp.tool()
def multiplicar(a: int, b: int) -> int:
    """Multiplica dos números enteros."""
    return a * b


@mcp.tool()
def eco(texto: str) -> str:
    """Devuelve el mismo texto recibido."""
    return texto


if __name__ == "__main__":
    mcp.run()
