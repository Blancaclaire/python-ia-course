import asyncio

# ---------------------------------------------------------------------------
# Lección 9 · async / await
# Las TRES funciones son asíncronas (`async def`): no les quites el `async`.
# Sustituye cada `...` por tu código. No hace falta escribir asyncio.run():
# el comprobador ya ejecuta tus funciones por ti.
# ---------------------------------------------------------------------------


# TAREA 1 -------------------------------------------------------------------
async def obtener_dato(nombre: str, espera: float = 0.1) -> str:
    """Simula pedir un dato por la red.

    Qué hacer:
      1. Esperar `espera` segundos SIN bloquear:  await asyncio.sleep(...)
         (NO uses time.sleep: bloquearía a las demás tareas).
      2. Devolver el texto "dato:" + nombre, con un f-string.

    Ejemplos:
      await obtener_dato("x", 0)    ->  "dato:x"     (sin esperar)
      await obtener_dato("hola")    ->  "dato:hola"  (tras esperar 0.1 s)
    """
    ...


# TAREA 2 -------------------------------------------------------------------
async def obtener_todos(nombres: list[str]) -> list[str]:
    """Pide el dato de TODOS los nombres A LA VEZ y devuelve una lista.

    Qué hacer:
      1. Crear una lista de corrutinas llamando a obtener_dato(n) para cada
         nombre (pásale solo el nombre: usa la espera por defecto).
      2. Lanzarlas todas juntas con asyncio.gather(*esa_lista)
         (el * "desempaqueta" la lista) y hacer await al gather.
      3. Devolver el resultado convertido con list(...).

    Ejemplo:
      await obtener_todos(["a", "b", "c"])  ->  ["dato:a", "dato:b", "dato:c"]

    El test mide el tiempo: con 5 nombres debe tardar ~0.1 s (todas a la vez),
    no 0.5 s (una detrás de otra). Por eso no vale un for con await dentro.
    """
    ...


# TAREA 3 -------------------------------------------------------------------
async def con_timeout(corrutina, segundos: float):
    """Espera a `corrutina` como máximo `segundos`.

    `corrutina` te llega YA CREADA (por ejemplo obtener_dato("x", 1)), así que
    NO le pongas paréntesis: solo hay que esperarla.

    Qué hacer:
      - Dentro de un try:  devolver  await asyncio.wait_for(corrutina, segundos)
      - except asyncio.TimeoutError:  devolver None

    Ejemplos:
      await con_timeout(obtener_dato("x", 0.01), 1)   ->  "dato:x"  (a tiempo)
      await con_timeout(obtener_dato("x", 1), 0.05)   ->  None      (tardó demasiado)
    """
    ...
