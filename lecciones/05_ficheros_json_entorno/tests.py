import os
import tempfile
from pathlib import Path

PISTAS = [
    "guardar_json (idea): son 3 pasos: crear la carpeta que falta, convertir el dict en texto JSON y escribir ese texto en el fichero. Empieza guardando el Path en una variable: destino = Path(ruta)",
    "guardar_json (código): destino.parent.mkdir(parents=True, exist_ok=True) crea la carpeta; texto = json.dumps(datos, indent=2, ensure_ascii=False) crea el JSON; y destino.write_text(texto, encoding=\"utf-8\") lo guarda",
    "cargar_json: es el camino inverso. Lee el fichero con Path(ruta).read_text(encoding=\"utf-8\") y pásale ese texto a json.loads(...). Pon `return` delante del resultado",
    "leer_variable: os.environ funciona como un dict, y los dicts tienen .get(clave, valor_por_defecto). Prueba: return os.environ.get(nombre, por_defecto)",
    "contar_palabras: lee el texto con Path(ruta).read_text(encoding=\"utf-8\"), pártelo con .split() (te da una lista de palabras) y cuenta los elementos con len(...)",
]


def test_guardar_y_cargar_json(ej):
    with tempfile.TemporaryDirectory() as tmp:
        ruta = str(Path(tmp) / "sub" / "datos.json")
        datos = {"nombre": "Ana", "tags": ["ia", "mcp"], "acento": "canción"}
        ej.guardar_json(datos, ruta)
        assert Path(ruta).exists(), "el fichero no se creó (¿creaste la carpeta?)"
        assert "canción" in Path(ruta).read_text(encoding="utf-8"), "usa ensure_ascii=False"
        assert ej.cargar_json(ruta) == datos


def test_leer_variable(ej):
    os.environ["VAR_DE_PRUEBA"] = "hola"
    assert ej.leer_variable("VAR_DE_PRUEBA") == "hola"
    assert ej.leer_variable("NO_EXISTE_XYZ") is None
    assert ej.leer_variable("NO_EXISTE_XYZ", "otro") == "otro"


def test_contar_palabras(ej):
    with tempfile.TemporaryDirectory() as tmp:
        ruta = Path(tmp) / "t.txt"
        ruta.write_text("uno dos\ntres   cuatro\n", encoding="utf-8")
        assert ej.contar_palabras(str(ruta)) == 4
