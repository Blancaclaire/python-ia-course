PISTAS = [
    "Cada función debe terminar con return (no print). Sustituye el ... por tu código con 4 espacios de sangría y no toques la línea del def.",
    "saludar: return f\"Hola, {nombre}!\"   calcular_coste: return round(tokens / 1000 * precio_por_1k, 6)",
    "media: numeros es una tupla. Si está vacía (if not numeros:) return 0; si no, return sum(numeros) / len(numeros)",
    "crear_config: los ** despliegan un dict dentro de otro y gana lo de la derecha: return {\"model\": \"gpt-4o\", \"temperature\": 0.7, **opciones}",
    "dividir_en_trozos: range(0, len(texto), tamano) da los puntos de corte; con una comprensión: [texto[i:i + tamano] for i in range(0, len(texto), tamano)]",
]


def test_saludar(ej):
    assert ej.saludar("Ana") == "Hola, Ana!", f"devolvió {ej.saludar('Ana')!r}"


def test_calcular_coste(ej):
    assert ej.calcular_coste(2000) == 0.01, f"calcular_coste(2000) = {ej.calcular_coste(2000)!r}"
    assert ej.calcular_coste(500, precio_por_1k=0.01) == 0.005


def test_media(ej):
    assert ej.media(2, 4, 6) == 4
    assert ej.media() == 0, "media() sin argumentos debe dar 0"


def test_crear_config(ej):
    assert ej.crear_config() == {"model": "gpt-4o", "temperature": 0.7}
    assert ej.crear_config(temperature=0.1, stream=True) == {"model": "gpt-4o", "temperature": 0.1, "stream": True}


def test_dividir_en_trozos(ej):
    assert ej.dividir_en_trozos("abcdefg", 3) == ["abc", "def", "g"]
    assert ej.dividir_en_trozos("", 3) == []


def test_type_hints(ej):
    # Comprobamos que has mantenido las anotaciones de tipo (las usarás en MCP).
    assert ej.saludar.__annotations__.get("nombre") is str, "no borres los type hints"
