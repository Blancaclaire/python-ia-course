PISTAS = [
    "Piensa en el esqueleto antes que en los detalles: 1) crear la lista `mensajes`, 2) un bucle `for _ in range(max_pasos):` con todo lo demás dentro, 3) un `raise` FUERA del bucle. Escribe primero esas tres piezas vacías.",
    "La lista empieza con un solo mensaje: mensajes = [{\"role\": \"user\", \"content\": pregunta}]",
    "Dentro del for, lo primero es preguntar al modelo: respuesta = modelo(mensajes). Luego mira respuesta[\"tipo\"]: si es \"texto\", haz return respuesta[\"contenido\"] (el return termina el agente).",
    "Si no es texto, guarda nombre = respuesta[\"nombre\"] y argumentos = respuesta[\"argumentos\"]. Para llamar a la herramienta: herramientas[nombre](**argumentos). El ** convierte {\"a\": 2, \"b\": 3} en a=2, b=3.",
    "Envuelve esa llamada en try/except: try: resultado = herramientas[nombre](**argumentos)  except Exception as e: resultado = f\"error: {e}\". Si la herramienta no existe salta un KeyError, que también cae en ese except.",
    "Después del try/except (no dentro) añade los dos mensajes con mensajes.append(...): primero el de role \"assistant\" con content f\"[llamada] {nombre} {argumentos}\" y luego {\"role\": \"tool\", \"name\": nombre, \"content\": str(resultado)}. Sin ellos el modelo falso nunca ve el resultado y se repite.",
    "Al final, alineado con el `for` (no dentro), escribe: raise RuntimeError(\"Se superó el máximo de pasos\"). Solo se llega ahí si el bucle terminó sin hacer return.",
]


def modelo_calculadora(mensajes):
    """Modelo falso: primero pide sumar(2, 3); cuando ve el resultado, contesta."""
    ultimo = mensajes[-1]
    if ultimo["role"] == "tool":
        return {"tipo": "texto", "contenido": f"El resultado es {ultimo['content']}"}
    return {"tipo": "herramienta", "nombre": "sumar", "argumentos": {"a": 2, "b": 3}}


def test_flujo_con_herramienta(ej):
    r = ej.ejecutar_agente(modelo_calculadora, {"sumar": lambda a, b: a + b}, "¿2+3?")
    assert r == "El resultado es 5", f"devolvió {r!r}"


def test_respuesta_directa(ej):
    modelo = lambda mensajes: {"tipo": "texto", "contenido": "hola " + mensajes[0]["content"]}
    assert ej.ejecutar_agente(modelo, {}, "mundo") == "hola mundo"


def test_historial_correcto(ej):
    vistos = []

    def modelo(mensajes):
        vistos.append([dict(m) for m in mensajes])
        return modelo_calculadora(mensajes)

    ej.ejecutar_agente(modelo, {"sumar": lambda a, b: a + b}, "¿2+3?")
    segundo = vistos[1]
    assert [m["role"] for m in segundo] == ["user", "assistant", "tool"], f"roles: {[m['role'] for m in segundo]}"
    assert segundo[2] == {"role": "tool", "name": "sumar", "content": "5"}, f"mensaje tool: {segundo[2]!r}"


def test_error_de_herramienta_no_mata_al_agente(ej):
    def rota(a, b):
        raise ValueError("boom")

    r = ej.ejecutar_agente(modelo_calculadora, {"sumar": rota}, "x")
    assert r == "El resultado es error: boom", f"devolvió {r!r}"


def test_herramienta_inexistente(ej):
    r = ej.ejecutar_agente(modelo_calculadora, {}, "x")
    assert r.startswith("El resultado es error"), f"devolvió {r!r}"


def test_limite_de_pasos(ej):
    siempre_herramienta = lambda m: {"tipo": "herramienta", "nombre": "t", "argumentos": {}}
    try:
        ej.ejecutar_agente(siempre_herramienta, {"t": lambda: 1}, "x", max_pasos=3)
    except RuntimeError:
        pass
    else:
        raise AssertionError("debía lanzar RuntimeError al superar max_pasos")
