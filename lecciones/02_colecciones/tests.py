PISTAS = [
    "Una lista va entre corchetes y un diccionario entre llaves con pares \"clave\": valor. Las posiciones de una lista empiezan en 0.",
    "Lista: modelos = [\"gpt-4o\", \"claude\", \"llama3\"] y, en otra línea, modelos.append(\"mistral\") (sin reasignar).",
    "primero = modelos[0]; para el último usa el índice negativo: ultimo = modelos[-1]",
    "Diccionario: config = {\"model\": \"gpt-4o\", \"temperature\": 0.2, \"max_tokens\": 500}. Añadir una clave: config[\"stream\"] = True",
    "La conversación es una lista de dos dicts: conversacion = [{\"role\": \"system\", \"content\": \"Eres un asistente\"}, mensaje_usuario]",
    "El mensaje del usuario está en la posición 1 y su texto en la clave \"content\": contenido_usuario = conversacion[1][\"content\"]",
    "set(...) convierte una lista en conjunto y quita repetidos: unicos = set([\"a\", \"b\", \"a\", \"c\", \"b\"])",
]


def test_lista_modelos(ej):
    assert ej.modelos == ["gpt-4o", "claude", "llama3", "mistral"], f"modelos = {ej.modelos!r}"


def test_primero_ultimo(ej):
    assert ej.primero == "gpt-4o", f"primero = {ej.primero!r}"
    assert ej.ultimo == "mistral", f"ultimo = {ej.ultimo!r}"


def test_config(ej):
    esperado = {"model": "gpt-4o", "temperature": 0.2, "max_tokens": 500, "stream": True}
    assert ej.config == esperado, f"config = {ej.config!r}"


def test_mensaje_usuario(ej):
    assert ej.mensaje_usuario == {"role": "user", "content": "Hola"}


def test_conversacion(ej):
    assert ej.conversacion == [
        {"role": "system", "content": "Eres un asistente"},
        {"role": "user", "content": "Hola"},
    ], f"conversacion = {ej.conversacion!r}"


def test_contenido_usuario(ej):
    assert ej.contenido_usuario == "Hola", f"contenido_usuario = {ej.contenido_usuario!r}"


def test_unicos(ej):
    assert ej.unicos == {"a", "b", "c"}, f"unicos = {ej.unicos!r} (debe ser un set)"
