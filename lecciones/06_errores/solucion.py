import json


def dividir(a: float, b: float) -> float | None:
    try:
        return a / b
    except ZeroDivisionError:
        return None


def parsear_json(texto: str) -> dict:
    try:
        return json.loads(texto)
    except json.JSONDecodeError:
        raise ValueError("JSON inválido")


def validar_temperatura(t: float) -> float:
    if not 0 <= t <= 2:
        raise ValueError(f"temperatura fuera de rango: {t}")
    return t


def ejecutar_seguro(funcion, *args) -> dict:
    try:
        return {"ok": True, "resultado": funcion(*args)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def reintentar(funcion, intentos: int = 3):
    ultimo_error = None
    for _ in range(intentos):
        try:
            return funcion()
        except Exception as e:
            ultimo_error = e
    raise ultimo_error
