import inspect
from typing import get_type_hints

TIPOS_JSON = {int: "integer", str: "string", float: "number", bool: "boolean", list: "array", dict: "object"}


def tipo_json(tipo) -> str:
    return TIPOS_JSON.get(tipo, "string")


def esquema_de_funcion(funcion) -> dict:
    pistas = get_type_hints(funcion)
    propiedades = {}
    obligatorios = []
    for nombre, parametro in inspect.signature(funcion).parameters.items():
        propiedades[nombre] = {"type": tipo_json(pistas.get(nombre, str))}
        if parametro.default is inspect.Parameter.empty:
            obligatorios.append(nombre)
    return {
        "name": funcion.__name__,
        "description": inspect.getdoc(funcion),
        "parameters": {"type": "object", "properties": propiedades, "required": obligatorios},
    }


def ejecutar_llamada(herramientas: dict, nombre: str, argumentos: dict):
    if nombre not in herramientas:
        return {"error": f"Herramienta desconocida: {nombre}"}
    try:
        return herramientas[nombre](**argumentos)
    except Exception as e:
        return {"error": str(e)}
