import time

PISTAS = [
    "obtener_dato: son dos líneas. Primero espera sin bloquear con `await asyncio.sleep(espera)` (NO time.sleep). Después devuelve el texto: return f\"dato:{nombre}\". La función debe seguir siendo `async def`.",
    "obtener_todos (idea): primero crea la lista de corrutinas SIN await: [obtener_dato(n) for n in nombres]. Luego pásala a asyncio.gather con un asterisco delante (*lista) para lanzarlas todas a la vez.",
    "obtener_todos (código): return list(await asyncio.gather(*[obtener_dato(n) for n in nombres]))  -> el list(...) asegura que devuelves una lista. Si tarda demasiado es que estás haciendo await en un for, una detrás de otra.",
    "con_timeout (idea): asyncio.wait_for(corrutina, segundos) espera como máximo `segundos` y, si se pasa, lanza asyncio.TimeoutError. Captúralo con try/except (lección 6). No escribas corrutina(): ya viene creada.",
    "con_timeout (código): try: return await asyncio.wait_for(corrutina, segundos)  except asyncio.TimeoutError: return None",
]


async def test_obtener_dato(ej):
    assert await ej.obtener_dato("x", 0) == "dato:x"


async def test_obtener_todos_en_orden_y_concurrente(ej):
    inicio = time.perf_counter()
    r = await ej.obtener_todos(["a", "b", "c", "d", "e"])
    duracion = time.perf_counter() - inicio
    assert r == ["dato:a", "dato:b", "dato:c", "dato:d", "dato:e"], f"resultado: {r!r}"
    assert isinstance(r, list), "devuelve una list (gather devuelve otra cosa en algunos casos)"
    assert duracion < 0.35, f"tardó {duracion:.2f}s: ¡no se están ejecutando a la vez! usa gather"


async def test_con_timeout(ej):
    assert await ej.con_timeout(ej.obtener_dato("x", 0.01), 1) == "dato:x"
    assert await ej.con_timeout(ej.obtener_dato("x", 1), 0.05) is None
