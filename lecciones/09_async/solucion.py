import asyncio


async def obtener_dato(nombre: str, espera: float = 0.1) -> str:
    await asyncio.sleep(espera)
    return f"dato:{nombre}"


async def obtener_todos(nombres: list[str]) -> list[str]:
    return list(await asyncio.gather(*[obtener_dato(n) for n in nombres]))


async def con_timeout(corrutina, segundos: float):
    try:
        return await asyncio.wait_for(corrutina, segundos)
    except asyncio.TimeoutError:
        return None
