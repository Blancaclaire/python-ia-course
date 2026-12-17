import dataclasses

PISTAS = [
    "Mensaje: escribe @dataclass en la línea de encima de `class Mensaje:`. Dentro de la clase, antes del def, dos líneas: `role: str` y `content: str` (con la misma sangría que el def)",
    "Mensaje.a_dict: devuelve un dict construido con los atributos del objeto: return {\"role\": self.role, \"content\": self.content}",
    "ConfigModelo: @dataclass encima y, en lugar del pass, tres líneas con `nombre: tipo = valor`. Para la lista: herramientas: list[str] = field(default_factory=list)",
    "Conversacion.__init__: def __init__(self, sistema): y dentro self.mensajes = [Mensaje(\"system\", sistema)]  (una lista con un único Mensaje dentro)",
    "Conversacion.anadir: def anadir(self, role, content): y dentro self.mensajes.append(Mensaje(role, content))",
    "a_lista: return [m.a_dict() for m in self.mensajes]   ·   total_caracteres: return sum(len(m.content) for m in self.mensajes)",
]


def test_mensaje(ej):
    assert dataclasses.is_dataclass(ej.Mensaje), "Mensaje debe ser una @dataclass"
    m = ej.Mensaje("user", "Hola")
    assert m.role == "user" and m.content == "Hola"
    assert m.a_dict() == {"role": "user", "content": "Hola"}


def test_config_modelo(ej):
    assert dataclasses.is_dataclass(ej.ConfigModelo), "ConfigModelo debe ser una @dataclass"
    c = ej.ConfigModelo()
    assert (c.modelo, c.temperatura, c.herramientas) == ("gpt-4o", 0.7, [])
    c.herramientas.append("x")
    assert ej.ConfigModelo().herramientas == [], "usa field(default_factory=list)"
    assert ej.ConfigModelo(temperatura=0.1).temperatura == 0.1


def test_conversacion(ej):
    c = ej.Conversacion("Eres un asistente")
    c.anadir("user", "Hola")
    c.anadir("assistant", "¡Buenas!")
    assert c.a_lista() == [
        {"role": "system", "content": "Eres un asistente"},
        {"role": "user", "content": "Hola"},
        {"role": "assistant", "content": "¡Buenas!"},
    ], f"a_lista() = {c.a_lista()!r}"
    assert c.total_caracteres() == len("Eres un asistente") + len("Hola") + len("¡Buenas!")
