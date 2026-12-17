"""Academia Python para IA: lector de lecciones y corrector de ejercicios.

Uso:
    python aprender.py                 -> lista de lecciones y tu progreso
    python aprender.py leer 1          -> muestra la lección 1
    python aprender.py comprobar 1     -> corrige tu ejercicio (lecciones/01_*/ejercicio.py)
    python aprender.py pista 1         -> te da una pista (cada vez, una más)
    python aprender.py solucion 1      -> muestra la solución (¡primero intenta tú!)
"""
import argparse
import asyncio
import contextlib
import importlib.util
import inspect
import io
import json
import sys
from pathlib import Path

import diagnostico

RAIZ = Path(__file__).parent
LECCIONES = RAIZ / "lecciones"
PROGRESO = RAIZ / "progreso.json"


def leer_progreso() -> dict:
    if PROGRESO.exists():
        return json.loads(PROGRESO.read_text(encoding="utf-8"))
    return {"completadas": [], "pistas": {}}


def guardar_progreso(datos: dict) -> None:
    PROGRESO.write_text(json.dumps(datos, indent=2), encoding="utf-8")


def carpetas() -> list[Path]:
    return sorted(p for p in LECCIONES.iterdir() if p.is_dir())


def buscar(numero: int) -> Path:
    for carpeta in carpetas():
        if carpeta.name.startswith(f"{numero:02d}_"):
            return carpeta
    sys.exit(f"No existe la lección {numero}. Usa: python aprender.py")


def titulo(carpeta: Path) -> str:
    primera = (carpeta / "leccion.md").read_text(encoding="utf-8").splitlines()[0]
    return primera.lstrip("# ").strip()


def cargar_modulo(ruta: Path, nombre: str):
    # Añadimos la carpeta al path para que el módulo pueda importar archivos vecinos.
    sys.path.insert(0, str(ruta.parent))
    try:
        spec = importlib.util.spec_from_file_location(nombre, ruta)
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        return modulo
    finally:
        sys.path.pop(0)


def cmd_lista(_args) -> None:
    progreso = leer_progreso()
    print("\n  ACADEMIA PYTHON PARA IA\n")
    for carpeta in carpetas():
        numero = int(carpeta.name[:2])
        marca = "[x]" if numero in progreso["completadas"] else "[ ]"
        print(f"  {marca} {numero:2d}. {titulo(carpeta)}")
    hechas = len(progreso["completadas"])
    print(f"\n  Progreso: {hechas}/{len(carpetas())}")
    print("  Siguiente paso: python aprender.py leer N   y luego   comprobar N\n")


def cmd_leer(args) -> None:
    carpeta = buscar(args.numero)
    print((carpeta / "leccion.md").read_text(encoding="utf-8"))
    if (carpeta / "tests.py").exists():
        print(f"\n>>> Tu ejercicio: {carpeta / 'ejercicio.py'}")
        print(f">>> Cuando acabes: python aprender.py comprobar {args.numero}\n")


def _relacionado(nombre_test: str, nombres: list[str], fuente: str) -> dict | None:
    """Línea del ejercicio a la que se refiere una prueba."""
    candidatos = list(nombres)
    partes = nombre_test.removeprefix("test_").split("_")
    candidatos += ["_".join(partes[:i]) for i in range(len(partes), 0, -1)]
    for c in candidatos:
        d = diagnostico.definicion(fuente, c)
        if d:
            return {**d, "nombre": c}
    return None


def _datos_error(error: BaseException, ruta: Path, fuente: str) -> dict:
    explicacion, consejo = diagnostico.explicar(error, fuente)
    info = diagnostico.linea_alumno(error, ruta, fuente) or {}
    return {
        "mensaje": f"{type(error).__name__}: {error}",
        "explicacion": explicacion,
        "consejo": consejo,
        "linea": info.get("linea"),
        "codigo": info.get("codigo"),
    }


def ejecutar_comprobacion(numero: int, contra_solucion: bool = False) -> dict:
    carpeta = buscar(numero)
    if not (carpeta / "tests.py").exists():
        sys.exit("Esta lección no tiene ejercicio automático.")
    objetivo = carpeta / ("solucion.py" if contra_solucion else "ejercicio.py")
    fuente = objetivo.read_text(encoding="utf-8")
    res = {"carga": None, "pruebas": [], "aprobadas": 0, "total": 0, "completada": False,
           "pendientes": diagnostico.pendientes(fuente), "salida": ""}
    captura = io.StringIO()
    with contextlib.redirect_stdout(captura):
        try:
            ej = cargar_modulo(objetivo, "ej")
        except (Exception, SystemExit) as error:  # el alumno puede haber escrito cualquier cosa
            res["carga"] = _datos_error(error, objetivo, fuente)
            res["salida"] = captura.getvalue()
            return res
        ruta_tests = carpeta / "tests.py"
        tests = cargar_modulo(ruta_tests, "tests_leccion")
        pruebas = [(n, f) for n, f in inspect.getmembers(tests, inspect.isfunction) if n.startswith("test_")]
        res["total"] = len(pruebas)
        sin_escribir = {p["nombre"] for p in res["pendientes"]}
        for nombre, funcion in pruebas:
            item = {"nombre": nombre.removeprefix("test_").replace("_", " "), "estado": "ok", "mensaje": "",
                    "explicacion": "", "consejo": "", "linea": None, "codigo": None,
                    "comprobacion": None, "tu_valor": None, "esperado": None}
            try:
                if inspect.iscoroutinefunction(funcion):
                    asyncio.run(funcion(ej))
                else:
                    funcion(ej)
                res["aprobadas"] += 1
            except AssertionError as error:
                item["estado"] = "fallo"
                item["mensaje"] = str(error)
                det = diagnostico.detalle_asercion(error, ruta_tests)
                for k in ("comprobacion", "tu_valor", "esperado"):
                    item[k] = det[k]
                rel = _relacionado(nombre, det["nombres"], fuente)
                if rel:
                    item.update(linea=rel["linea"], codigo=rel["codigo"])
                    if rel["nombre"] in sin_escribir:
                        item["explicacion"] = f"`{rel['nombre']}` todavía está sin escribir."
                        item["consejo"] = "Sustituye el `None` / `...` por tu código (mira la teoría y las pistas)."
                if not item["consejo"]:
                    if item["tu_valor"] == "None":
                        item["consejo"] = "Tu valor es `None`: falta rellenarlo, o a tu función le falta un `return`."
                    elif item["tu_valor"] is not None:
                        item["consejo"] = "Compara «tu valor» con «lo esperado»: fíjate en mayúsculas, espacios, tipo (texto vs número) y decimales."
                    else:
                        item["consejo"] = "Relee el enunciado de este punto y compáralo con tu código."
            except NotImplementedError:
                item["estado"] = "fallo"
                item["mensaje"] = "Aún no has escrito esta parte."
                item["consejo"] = "Quita el `raise NotImplementedError` y escribe tu código."
            except Exception as error:
                item["estado"] = "error"
                item.update(_datos_error(error, objetivo, fuente))
            res["pruebas"].append(item)
    res["salida"] = captura.getvalue()
    res["completada"] = res["aprobadas"] == res["total"]
    if res["completada"] and not contra_solucion:
        progreso = leer_progreso()
        if numero not in progreso["completadas"]:
            progreso["completadas"].append(numero)
            guardar_progreso(progreso)
    return res


def _imprimir_texto(res: dict, numero: int) -> None:
    if res["carga"]:
        c = res["carga"]
        print("\n[!] No he podido cargar tu ejercicio:")
        print(f"    {c['mensaje']}")
        if c["linea"]:
            print(f"    Línea {c['linea']}: {c['codigo']}")
        print(f"    Qué significa: {c['explicacion']}")
        print(f"    Cómo arreglarlo: {c['consejo']}")
        return
    print()
    for p in res["pruebas"]:
        marca = {"ok": "[OK]   ", "fallo": "[FALLO]", "error": "[ERROR]"}[p["estado"]]
        print(f"  {marca} {p['nombre']}")
        if p["estado"] == "ok":
            continue
        for texto in (p["mensaje"], p["explicacion"]):
            if texto:
                print(f"          -> {texto}")
        if p["tu_valor"] is not None:
            print(f"          Tu código da: {p['tu_valor']}   |   Se esperaba: {p['esperado']}")
        elif p["comprobacion"]:
            print(f"          El corrector comprueba que: {p['comprobacion']}")
        if p["linea"]:
            print(f"          Mira la línea {p['linea']}: {p['codigo']}")
        if p["consejo"]:
            print(f"          Consejo: {p['consejo']}")
    print(f"\n  Resultado: {res['aprobadas']}/{res['total']}")
    if res["completada"]:
        print("  ¡Lección completada! Sigue con la siguiente.\n")
    else:
        print(f"  Pista: python aprender.py pista {numero}\n")


def cmd_comprobar(args) -> None:
    res = ejecutar_comprobacion(args.numero, args.contra_solucion)
    if args.json:
        print(json.dumps(res, ensure_ascii=False))
        return
    if res["salida"]:
        print(f"\n  Tu código ha imprimido:\n{res['salida']}")
    _imprimir_texto(res, args.numero)
    if res["carga"] or not res["completada"]:
        sys.exit(1)

def cmd_pista(args) -> None:
    carpeta = buscar(args.numero)
    pistas = cargar_modulo(carpeta / "tests.py", "tests_leccion").PISTAS
    progreso = leer_progreso()
    vistas = progreso["pistas"].get(str(args.numero), 0)
    if vistas >= len(pistas):
        print("Ya has visto todas las pistas. Si sigues atascado: python aprender.py solucion", args.numero)
        return
    print(f"\n  Pista {vistas + 1}/{len(pistas)}: {pistas[vistas]}\n")
    progreso["pistas"][str(args.numero)] = vistas + 1
    guardar_progreso(progreso)


def cmd_solucion(args) -> None:
    carpeta = buscar(args.numero)
    ruta = carpeta / "solucion.py"
    if not ruta.exists():
        sys.exit("Esta lección no tiene solución.")
    print(ruta.read_text(encoding="utf-8"))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Academia Python para IA")
    sub = parser.add_subparsers(dest="comando")
    sub.add_parser("lista")
    for nombre in ("leer", "comprobar", "pista", "solucion"):
        p = sub.add_parser(nombre)
        p.add_argument("numero", type=int)
        if nombre == "comprobar":
            p.add_argument("--contra-solucion", action="store_true", help=argparse.SUPPRESS)
            p.add_argument("--json", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    comandos = {
        None: cmd_lista, "lista": cmd_lista, "leer": cmd_leer,
        "comprobar": cmd_comprobar, "pista": cmd_pista, "solucion": cmd_solucion,
    }
    comandos[args.comando](args)


if __name__ == "__main__":
    main()
