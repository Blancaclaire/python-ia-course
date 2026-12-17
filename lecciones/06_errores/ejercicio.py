"""Lección 6 · Errores y excepciones.

Rellena las 5 funciones: sustituye cada `...` por tu código.
NO cambies los nombres ni los parámetros de las funciones.
Comprueba tu trabajo con:  python aprender.py comprobar 6
"""
import json   # lo necesitas en la tarea 2 (json.loads y json.JSONDecodeError)


# ---------------------------------------------------------------------------
# Tarea 1
# ---------------------------------------------------------------------------
def dividir(a: float, b: float) -> float | None:
    """Devuelve a / b. Si b es 0, devuelve None en vez de dejar que el programa se caiga.

    Herramienta: try / except ZeroDivisionError.
      - Dentro del `try`: devuelve la división.
      - Dentro del `except ZeroDivisionError`: devuelve None.
    No hace falta ningún `if`.

    Ejemplos:
        dividir(6, 3)   # -> 2.0
        dividir(1, 0)   # -> None
    """
    ...


# ---------------------------------------------------------------------------
# Tarea 2
# ---------------------------------------------------------------------------
def parsear_json(texto: str) -> dict:
    """Convierte el texto JSON `texto` en un dict usando json.loads.

    Si el texto NO es JSON válido, json.loads lanza json.JSONDecodeError.
    Captúralo y, en su lugar, lanza tú:   ValueError("JSON inválido")
    (El mensaje debe contener la palabra "JSON".)

    Herramienta: try / except json.JSONDecodeError y, dentro del except, un `raise`.

    Ejemplos:
        parsear_json('{"a": 1}')          # -> {"a": 1}
        parsear_json('{esto no es json')  # lanza ValueError: JSON inválido
    """
    ...


# ---------------------------------------------------------------------------
# Tarea 3
# ---------------------------------------------------------------------------
def validar_temperatura(t: float) -> float:
    """Si t está entre 0 y 2 (el 0 y el 2 también valen), devuelve t sin cambiarlo.
    Si no, lanza un ValueError cuyo mensaje contenga la palabra "temperatura".

    Herramientas: comparación encadenada  0 <= t <= 2 , `not`  y  raise ValueError("...").

    Ejemplos:
        validar_temperatura(0.5)  # -> 0.5
        validar_temperatura(2)    # -> 2
        validar_temperatura(5)    # lanza ValueError: temperatura fuera de rango: 5
    """
    ...


# ---------------------------------------------------------------------------
# Tarea 4
# ---------------------------------------------------------------------------
def ejecutar_seguro(funcion, *args) -> dict:
    """Llama a funcion(*args) sin dejar que un error tumbe el programa.

    `funcion` es una función (sin paréntesis = la función en sí) y `args` es una
    tupla con los argumentos que hay que pasarle. Para repartirlos: funcion(*args).

    Devuelve SIEMPRE un dict:
      - Si va bien:  {"ok": True,  "resultado": <lo que devolvió funcion>}
      - Si falla:    {"ok": False, "error": <el mensaje del error como texto>}

    Herramienta: try / except Exception as e, y str(e) para obtener el mensaje.

    Ejemplos:
        ejecutar_seguro(max, 3, 8)        # -> {"ok": True, "resultado": 8}
        ejecutar_seguro(lambda: 1 / 0)    # -> {"ok": False, "error": "division by zero"}
    """
    ...


# ---------------------------------------------------------------------------
# Tarea 5
# ---------------------------------------------------------------------------
def reintentar(funcion, intentos: int = 3):
    """Llama a funcion() (sin argumentos) hasta `intentos` veces.

    - En cuanto una llamada funcione, devuelve su resultado (y ya no la vuelvas a llamar).
    - Si falla, guarda el error en una variable y prueba otra vez.
    - Si TODOS los intentos fallan, relanza el último error guardado con `raise`.

    Herramientas: for ... in range(intentos), try / except Exception as e,
    una variable para recordar el último error, y un `raise` FUERA del bucle.

    Ejemplo: si `conectar` falla las dos primeras veces y a la tercera devuelve "listo":
        reintentar(conectar, intentos=3)   # -> "listo"   (se ha llamado 3 veces)
        reintentar(conectar, intentos=2)   # relanza el error del 2.º intento
    """
    ...
