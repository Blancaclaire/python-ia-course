"""Lección 7 · Clases y dataclasses.

Aquí no rellenas funciones sueltas: completas 3 clases.
NO cambies los nombres de las clases ni de los métodos.
Comprueba tu trabajo con:  python aprender.py comprobar 7
"""
from dataclasses import dataclass, field, asdict
# dataclass -> el decorador @dataclass que convierte una clase en dataclass
# field     -> para field(default_factory=list): una lista vacía NUEVA por objeto
# asdict    -> por si quieres convertir una dataclass en dict (opcional)


# ---------------------------------------------------------------------------
# Tarea 1 · Mensaje
# ---------------------------------------------------------------------------
# Convierte esta clase en una dataclass:
#   a) Escribe @dataclass en la línea JUSTO ENCIMA de `class Mensaje:`.
#   b) Al principio del cuerpo de la clase (antes de `def a_dict`), declara
#      dos campos de texto, en este orden:   role: str   y   content: str
#   c) Escribe el método a_dict: debe devolver un dict con las claves "role"
#      y "content" y los valores de ESTE objeto (self.role y self.content).
#
# Ejemplo de uso cuando esté terminada:
#   m = Mensaje("user", "Hola")
#   m.role        # -> "user"
#   m.content     # -> "Hola"
#   m.a_dict()    # -> {"role": "user", "content": "Hola"}
class Mensaje:
    def a_dict(self) -> dict:
        ...


# ---------------------------------------------------------------------------
# Tarea 2 · ConfigModelo
# ---------------------------------------------------------------------------
# Convierte esta clase en una dataclass (pon @dataclass encima) y sustituye
# el `pass` por estos tres campos, cada uno con su valor por defecto:
#   modelo       -> tipo str,       por defecto "gpt-4o"
#   temperatura  -> tipo float,     por defecto 0.7
#   herramientas -> tipo list[str], por defecto una lista vacía.
#                   ¡OJO! NO escribas `= []` (da ValueError). Usa:
#                   field(default_factory=list)
#
# Ejemplo de uso cuando esté terminada:
#   ConfigModelo()                  # -> modelo="gpt-4o", temperatura=0.7, herramientas=[]
#   ConfigModelo(temperatura=0.1)   # -> igual, pero con temperatura=0.1
#   Cada ConfigModelo() debe tener SU PROPIA lista de herramientas.
class ConfigModelo:
    pass


# ---------------------------------------------------------------------------
# Tarea 3 · Conversacion
# ---------------------------------------------------------------------------
# Clase NORMAL (sin @dataclass). Sustituye el `pass` por estos 4 métodos
# (recuerda: todos llevan `self` como primer parámetro):
#
#   __init__(self, sistema: str)
#       Guarda en self.mensajes una lista que empieza con UN mensaje:
#       un Mensaje con role "system" y content igual a `sistema`.
#
#   anadir(self, role: str, content: str) -> None
#       Crea un Mensaje con esos datos y lo añade al FINAL de self.mensajes
#       (con .append). No devuelve nada.
#
#   a_lista(self) -> list[dict]
#       Devuelve una lista con el a_dict() de cada mensaje, en el mismo orden.
#       Herramienta: lista por comprensión  [... for m in self.mensajes]
#
#   total_caracteres(self) -> int
#       Devuelve la suma de len(m.content) de todos los mensajes.
#       Herramienta: sum(... for m in self.mensajes)
#
# Ejemplo de uso cuando esté terminada:
#   c = Conversacion("Eres un asistente")
#   c.anadir("user", "Hola")
#   c.a_lista()           # -> [{"role": "system", "content": "Eres un asistente"},
#                         #     {"role": "user", "content": "Hola"}]
#   c.total_caracteres()  # -> 21   (17 letras de "Eres un asistente" + 4 de "Hola")
class Conversacion:
    pass
