import inspect
from typing import get_type_hints

# ---------------------------------------------------------------------------
# Lección 12 · Herramientas (tools) y esquemas JSON
# Completa las tres funciones sustituyendo cada `...` por tu código.
# No cambies TIPOS_JSON: es la tabla de traducción de tipos Python -> JSON.
# ---------------------------------------------------------------------------

TIPOS_JSON = {int: "integer", str: "string", float: "number", bool: "boolean", list: "array", dict: "object"}


# TAREA 1 -------------------------------------------------------------------
def tipo_json(tipo) -> str:
    """Traduce un tipo de Python al nombre JSON usando TIPOS_JSON.
    Si el tipo no está en el diccionario, devuelve "string".

    Qué hacer: una sola línea con  TIPOS_JSON.get(<clave>, <valor por defecto>)

    Ejemplos (fíjate: se pasa el TIPO, int, no un número como 5):
      tipo_json(int)      ->  "integer"
      tipo_json(float)    ->  "number"
      tipo_json(bool)     ->  "boolean"
      tipo_json(object)   ->  "string"    (no está en TIPOS_JSON)
    """
    ...


# TAREA 2 -------------------------------------------------------------------
def esquema_de_funcion(funcion) -> dict:
    """Genera el esquema de la herramienta a partir de la función:
    {"name": <nombre>,
     "description": <docstring, inspect.getdoc>,
     "parameters": {"type": "object",
                    "properties": {<param>: {"type": <tipo json>}, ...},
                    "required": [<params sin valor por defecto>]}}
    Pista: inspect.signature(funcion).parameters y get_type_hints(funcion).

    De dónde sale cada dato:
      - nombre       ->  funcion.__name__          (sin paréntesis)
      - descripción  ->  inspect.getdoc(funcion)
      - tipos        ->  get_type_hints(funcion), un dict {param: tipo}
                         (léelo con .get(nombre, str) por si falta alguno)
      - parámetros   ->  for nombre, parametro in inspect.signature(funcion).parameters.items():
      - obligatorio  ->  parametro.default is inspect.Parameter.empty

    Ejemplo, con:
      def sumar(a: int, b: int = 0) -> int:
          '''Suma dos enteros.'''
    esquema_de_funcion(sumar) ->
      {"name": "sumar",
       "description": "Suma dos enteros.",
       "parameters": {"type": "object",
                      "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}},
                      "required": ["a"]}}          (b tiene "= 0", así que es opcional)
    """
    ...


# TAREA 3 -------------------------------------------------------------------
def ejecutar_llamada(herramientas: dict, nombre: str, argumentos: dict):
    """`herramientas` es {nombre: función}. Ejecuta herramientas[nombre](**argumentos)
    y devuelve el resultado.
    - Si `nombre` no existe: devuelve {"error": f"Herramienta desconocida: {nombre}"}
    - Si la función lanza una excepción: devuelve {"error": str(e)}

    Qué hacer, en orden:
      1. if nombre not in herramientas: devolver el dict de error.
      2. try: devolver herramientas[nombre](**argumentos)
         (** convierte {"a": 2, "b": 3} en a=2, b=3)
      3. except Exception as e: devolver {"error": str(e)}

    Ejemplos, con h = {"sumar": sumar}:
      ejecutar_llamada(h, "sumar", {"a": 2, "b": 3})  ->  5
      ejecutar_llamada(h, "nada", {})                 ->  {"error": "Herramienta desconocida: nada"}
      ejecutar_llamada(h, "sumar", {"z": 1})          ->  {"error": "sumar() got an unexpected keyword argument 'z'"}
    """
    ...
