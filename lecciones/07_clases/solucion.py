from dataclasses import dataclass, field


@dataclass
class Mensaje:
    role: str
    content: str

    def a_dict(self) -> dict:
        return {"role": self.role, "content": self.content}


@dataclass
class ConfigModelo:
    modelo: str = "gpt-4o"
    temperatura: float = 0.7
    herramientas: list[str] = field(default_factory=list)


class Conversacion:
    def __init__(self, sistema: str):
        self.mensajes = [Mensaje("system", sistema)]

    def anadir(self, role: str, content: str) -> None:
        self.mensajes.append(Mensaje(role, content))

    def a_lista(self) -> list[dict]:
        return [m.a_dict() for m in self.mensajes]

    def total_caracteres(self) -> int:
        return sum(len(m.content) for m in self.mensajes)
