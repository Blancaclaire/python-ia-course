PISTAS = [
    "dividir: no uses `if`. Pon la división dentro de un `try:` con su `return`, y debajo un `except ZeroDivisionError:` que haga `return None`",
    "parsear_json: igual que dividir, pero el error a capturar es json.JSONDecodeError y, dentro del except, en vez de devolver algo lanzas otro error: raise ValueError(\"JSON inválido\")",
    "validar_temperatura: primero el caso malo: if not 0 <= t <= 2: raise ValueError(\"temperatura fuera de rango\"). Si no entra en el if, simplemente return t",
    "ejecutar_seguro: dentro del try devuelve el dict de éxito llamando a funcion(*args) (con asterisco para repartir los argumentos). En `except Exception as e:` devuelve {\"ok\": False, \"error\": str(e)}",
    "reintentar (idea): un bucle `for _ in range(intentos):` con un try/except dentro. En el try haces `return funcion()` (si funciona, sale de todo). En el except guardas el error: ultimo_error = e",
    "reintentar (final): si el bucle termina sin haber hecho return, es que todo falló. Justo después del bucle (sin sangría de bucle) escribe raise ultimo_error. Crea ultimo_error = None antes del bucle",
]


def test_dividir(ej):
    assert ej.dividir(6, 3) == 2
    assert ej.dividir(1, 0) is None


def test_parsear_json(ej):
    assert ej.parsear_json('{"a": 1}') == {"a": 1}
    try:
        ej.parsear_json("{esto no es json")
    except ValueError as e:
        assert "JSON" in str(e)
    else:
        raise AssertionError("debía lanzar ValueError con JSON roto")


def test_validar_temperatura(ej):
    assert ej.validar_temperatura(0.5) == 0.5
    assert ej.validar_temperatura(2) == 2
    try:
        ej.validar_temperatura(5)
    except ValueError as e:
        assert "temperatura" in str(e).lower()
    else:
        raise AssertionError("debía lanzar ValueError con 5")


def test_ejecutar_seguro(ej):
    assert ej.ejecutar_seguro(lambda a, b: a + b, 1, 2) == {"ok": True, "resultado": 3}
    r = ej.ejecutar_seguro(lambda: 1 / 0)
    assert r["ok"] is False and "division" in r["error"], f"devolvió {r!r}"


def test_reintentar(ej):
    llamadas = []

    def inestable():
        llamadas.append(1)
        if len(llamadas) < 3:
            raise RuntimeError("fallo temporal")
        return "listo"

    assert ej.reintentar(inestable, intentos=3) == "listo"
    assert len(llamadas) == 3


def test_reintentar_agotado(ej):
    def siempre_falla():
        raise KeyError("x")

    try:
        ej.reintentar(siempre_falla, intentos=2)
    except KeyError:
        pass
    else:
        raise AssertionError("debía relanzar la última excepción")
