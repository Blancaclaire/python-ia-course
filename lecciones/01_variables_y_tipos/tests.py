PISTAS = [
    "Cada tarea es 'nombre = valor'. El texto va entre comillas (\"gpt-4o\"); los números, sin comillas y con punto decimal (0.7, 1000).",
    "Para el mensaje usa una f-string: una f delante de las comillas y cada variable entre llaves, por ejemplo f\"Hola {nombre}\". Comprueba espacios y mayúsculas.",
    "mensaje = f\"Usando {modelo} con temperatura {temperatura}\"",
    "El coste es una cuenta: divide los tokens entre 1000 y multiplica por el precio del paquete. coste = max_tokens / 1000 * 0.005",
    "Una comparación (>, <, ==) ya produce True o False, así que guarda directamente su resultado: es_creativo = temperatura > 0.5",
    "En Python, quitar espacios de los lados es .strip() (no .trim()) y pasar a mayúsculas es .upper(). Encadénalos: \"  agente de ventas  \".strip().upper()",
]


def test_modelo(ej):
    assert ej.modelo == "gpt-4o", f"modelo debe ser 'gpt-4o', ahora es {ej.modelo!r}"


def test_temperatura(ej):
    assert isinstance(ej.temperatura, float), "temperatura debe ser un float (0.7)"
    assert ej.temperatura == 0.7


def test_max_tokens(ej):
    assert isinstance(ej.max_tokens, int) and ej.max_tokens == 1000


def test_mensaje(ej):
    assert ej.mensaje == "Usando gpt-4o con temperatura 0.7", f"ahora vale {ej.mensaje!r}"


def test_coste(ej):
    assert ej.coste is not None and abs(ej.coste - 0.005) < 1e-9, f"coste debería ser 0.005, es {ej.coste!r}"


def test_es_creativo(ej):
    assert ej.es_creativo is True, "0.7 > 0.5 debería dar True"


def test_titulo(ej):
    assert ej.titulo == "AGENTE DE VENTAS", f"ahora vale {ej.titulo!r}"
