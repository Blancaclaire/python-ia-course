PISTAS = [
    "tipo_json: los diccionarios tienen .get(clave, valor_si_no_está). Es una línea: return TIPOS_JSON.get(tipo, \"string\")",
    "esquema_de_funcion (preparación): pistas = get_type_hints(funcion); propiedades = {}; obligatorios = []. El nombre es funcion.__name__ y la descripción inspect.getdoc(funcion).",
    "esquema_de_funcion (bucle): for nombre, p in inspect.signature(funcion).parameters.items(): propiedades[nombre] = {\"type\": tipo_json(pistas.get(nombre, str))}",
    "required: dentro del mismo bucle, si p.default is inspect.Parameter.empty (no tiene valor por defecto), haz obligatorios.append(nombre). Al final: return {\"name\": ..., \"description\": ..., \"parameters\": {\"type\": \"object\", \"properties\": propiedades, \"required\": obligatorios}}",
    "ejecutar_llamada: if nombre not in herramientas: return {\"error\": f\"Herramienta desconocida: {nombre}\"}. Después: try: return herramientas[nombre](**argumentos)  except Exception as e: return {\"error\": str(e)}",
]


def sumar(a: int, b: int = 0) -> int:
    """Suma dos enteros."""
    return a + b


def buscar(consulta: str, limite: int, exacto: bool = False, tags: list = None) -> list:
    """Busca documentos."""
    return []


def test_tipo_json(ej):
    assert ej.tipo_json(int) == "integer"
    assert ej.tipo_json(float) == "number"
    assert ej.tipo_json(bool) == "boolean"
    assert ej.tipo_json(list) == "array"
    assert ej.tipo_json(object) == "string"


def test_esquema_simple(ej):
    assert ej.esquema_de_funcion(sumar) == {
        "name": "sumar",
        "description": "Suma dos enteros.",
        "parameters": {
            "type": "object",
            "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}},
            "required": ["a"],
        },
    }, f"esquema = {ej.esquema_de_funcion(sumar)!r}"


def test_esquema_varios_tipos(ej):
    p = ej.esquema_de_funcion(buscar)["parameters"]
    assert p["properties"]["consulta"] == {"type": "string"}
    assert p["properties"]["exacto"] == {"type": "boolean"}
    assert p["properties"]["limite"] == {"type": "integer"}
    assert p["required"] == ["consulta", "limite"], f"required = {p['required']!r}"


def test_ejecutar_llamada(ej):
    h = {"sumar": sumar}
    assert ej.ejecutar_llamada(h, "sumar", {"a": 2, "b": 3}) == 5
    assert ej.ejecutar_llamada(h, "nada", {}) == {"error": "Herramienta desconocida: nada"}
    r = ej.ejecutar_llamada(h, "sumar", {"z": 1})
    assert isinstance(r, dict) and "error" in r, f"argumentos incorrectos deben devolver error, devolvió {r!r}"
