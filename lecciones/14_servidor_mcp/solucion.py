from mcp.server.fastmcp import FastMCP

mcp = FastMCP("notas")


@mcp.tool()
def sumar(a: int, b: int) -> int:
    """Suma dos números enteros."""
    return a + b


@mcp.tool()
def saludar(nombre: str, formal: bool = False) -> str:
    """Saluda a una persona, de forma formal o informal."""
    if formal:
        return f"Buenos días, {nombre}"
    return f"Hola, {nombre}"


@mcp.resource("config://version")
def version() -> str:
    """Versión del servidor."""
    return "1.0"


if __name__ == "__main__":
    mcp.run()
