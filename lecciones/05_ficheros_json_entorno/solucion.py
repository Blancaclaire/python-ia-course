import json
import os
from pathlib import Path


def guardar_json(datos: dict, ruta: str) -> None:
    destino = Path(ruta)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8")


def cargar_json(ruta: str) -> dict:
    return json.loads(Path(ruta).read_text(encoding="utf-8"))


def leer_variable(nombre: str, por_defecto: str | None = None) -> str | None:
    return os.environ.get(nombre, por_defecto)


def contar_palabras(ruta: str) -> int:
    return len(Path(ruta).read_text(encoding="utf-8").split())
