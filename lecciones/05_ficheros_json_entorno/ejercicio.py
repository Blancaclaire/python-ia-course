"""Lección 5 · Ficheros, JSON y variables de entorno.

Rellena las 4 funciones: sustituye cada `...` por tu código.
Los `import` de arriba ya están hechos; NO cambies los nombres de las funciones.
Comprueba tu trabajo con:  python aprender.py comprobar 5
"""
import json               # para json.dumps (dict -> texto) y json.loads (texto -> dict)
import os                 # para os.environ (las variables de entorno)
from pathlib import Path  # para manejar rutas: Path("carpeta") / "fichero.txt"


# ---------------------------------------------------------------------------
# Tarea 1
# ---------------------------------------------------------------------------
def guardar_json(datos: dict, ruta: str) -> None:
    """Guarda el diccionario `datos` en el fichero `ruta`, en formato JSON.

    Qué tiene que hacer, en orden:
      1. Convertir el texto `ruta` en un Path:            Path(ruta)
      2. Crear las carpetas que falten hasta el fichero:  .parent.mkdir(parents=True, exist_ok=True)
      3. Convertir `datos` en texto JSON con json.dumps, usando
         indent=2 (bonito, una clave por línea) y ensure_ascii=False (tildes legibles).
      4. Escribir ese texto en el fichero con .write_text(..., encoding="utf-8").

    No devuelve nada (por eso pone `-> None`).

    Ejemplo:
        guardar_json({"nombre": "Ana", "ciudad": "Cádiz"}, "salida/persona.json")
        # Crea la carpeta salida/ (si no existía) y dentro persona.json con:
        # {
        #   "nombre": "Ana",
        #   "ciudad": "Cádiz"
        # }
    """
    ...


# ---------------------------------------------------------------------------
# Tarea 2
# ---------------------------------------------------------------------------
def cargar_json(ruta: str) -> dict:
    """Lee el fichero JSON que hay en `ruta` y DEVUELVE su contenido como dict.

    Es lo contrario de guardar_json. Dos pasos:
      1. Leer el fichero como texto:      Path(ruta).read_text(encoding="utf-8")
      2. Convertir ese texto en un dict:  json.loads(texto)
    ¡No olvides el `return`!

    Ejemplo (si antes guardaste el fichero de la tarea 1):
        cargar_json("salida/persona.json")  # -> {"nombre": "Ana", "ciudad": "Cádiz"}
    """
    ...


# ---------------------------------------------------------------------------
# Tarea 3
# ---------------------------------------------------------------------------
def leer_variable(nombre: str, por_defecto: str | None = None) -> str | None:
    """Devuelve el valor de la variable de entorno llamada `nombre`.
    Si esa variable no existe, devuelve `por_defecto` (que vale None si no te lo pasan).

    Pista: os.environ se usa como un diccionario, y los diccionarios tienen
    .get(clave, valor_si_no_existe). Basta con una línea con `return`.

    Ejemplos (suponiendo que existe MODELO="gpt-4o-mini" y NO existe COLOR):
        leer_variable("MODELO")            # -> "gpt-4o-mini"
        leer_variable("COLOR")             # -> None
        leer_variable("COLOR", "azul")     # -> "azul"
    """
    ...


# ---------------------------------------------------------------------------
# Tarea 4
# ---------------------------------------------------------------------------
def contar_palabras(ruta: str) -> int:
    """Abre el fichero de texto `ruta` y devuelve CUÁNTAS palabras tiene (un int).

    Pasos:
      1. Leer el texto:        Path(ruta).read_text(encoding="utf-8")
      2. Partirlo en palabras: texto.split()   (sin nada entre los paréntesis:
         así ignora los espacios repetidos y los saltos de línea)
      3. Contar los trozos:    len(...)

    Ejemplo: si el fichero contiene "uno dos\\ntres   cuatro\\n"
        contar_palabras("ese_fichero.txt")  # -> 4
    """
    ...
