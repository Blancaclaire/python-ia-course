"""Traduce los errores de Python a explicaciones en español, con la línea
de TU código donde ocurren y un consejo concreto para arreglarlos."""
import ast
import builtins
import difflib
import inspect
import re
import traceback
import types
from pathlib import Path


# ---------- utilidades sobre el código del alumno ----------

def identificadores(fuente: str) -> set[str]:
    """Nombres que el alumno ha definido (variables, funciones, clases...)."""
    try:
        arbol = ast.parse(fuente)
    except SyntaxError:
        return set(re.findall(r"^\s*(?:def |class )?([A-Za-z_]\w*)\s*(?:=|\()", fuente, re.M))
    nombres = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            nombres.add(nodo.name)
        elif isinstance(nodo, ast.Name) and isinstance(nodo.ctx, ast.Store):
            nombres.add(nodo.id)
        elif isinstance(nodo, ast.arg):
            nombres.add(nodo.arg)
        elif isinstance(nodo, (ast.Import, ast.ImportFrom)):
            for alias in nodo.names:
                nombres.add((alias.asname or alias.name).split(".")[0])
    return nombres


def pendientes(fuente: str) -> list[dict]:
    """Partes de la plantilla que el alumno aún no ha escrito."""
    try:
        arbol = ast.parse(fuente)
    except SyntaxError:
        return []
    lineas = fuente.splitlines()
    res = []
    for nodo in arbol.body:
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)):
            cuerpo = nodo.body
            if cuerpo and isinstance(cuerpo[0], ast.Expr) and isinstance(getattr(cuerpo[0], "value", None), ast.Constant) \
                    and isinstance(cuerpo[0].value.value, str):
                cuerpo = cuerpo[1:]
            vacio = all(
                isinstance(s, ast.Pass)
                or (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) and s.value.value is Ellipsis)
                for s in cuerpo
            )
            if vacio:
                res.append({"linea": nodo.lineno, "nombre": nodo.name, "tipo": "funcion"})
        elif isinstance(nodo, ast.Assign) and isinstance(nodo.value, ast.Constant) and nodo.value.value is None:
            for t in nodo.targets:
                if isinstance(t, ast.Name):
                    res.append({"linea": nodo.lineno, "nombre": t.id, "tipo": "variable"})
    for r in res:
        r["codigo"] = lineas[r["linea"] - 1].strip() if r["linea"] <= len(lineas) else ""
    return res


def definicion(fuente: str, nombre: str) -> dict | None:
    """Línea donde el alumno define `nombre` (def o asignación de nivel superior)."""
    lineas = fuente.splitlines()
    patron = re.compile(rf"^(?:async\s+def|def|class)\s+{re.escape(nombre)}\b|^{re.escape(nombre)}\s*(?::[^=]+)?=(?!=)")
    for i, linea in enumerate(lineas, 1):
        if patron.match(linea):
            return {"linea": i, "codigo": linea.strip()}
    return None


def _cercano(palabra: str, opciones, corte: float = 0.6) -> str | None:
    opciones = [o for o in opciones if not o.startswith("__")]
    c = difflib.get_close_matches(palabra, opciones, n=1, cutoff=corte)
    return c[0] if c else None


# ---------- explicación según el tipo de error ----------

def _sintaxis(e: SyntaxError) -> tuple[str, str]:
    m = (e.msg or "").lower()
    if isinstance(e, TabError):
        return ("Mezclas tabuladores y espacios en la sangría.", "Usa siempre 4 espacios (la tecla Tab del editor ya los pone).")
    if isinstance(e, IndentationError) or "indent" in m:
        if "expected an indented block" in m:
            return ("Después de una línea que acaba en `:` (if, for, def, else...) la siguiente debe ir con sangría.",
                    "Pon 4 espacios al inicio de la línea de dentro del bloque.")
        if "unexpected indent" in m:
            return ("Esta línea tiene sangría de más.", "Quita los espacios del principio para alinearla con la anterior.")
        return ("La sangría (espacios al inicio) no es coherente con las líneas de arriba.",
                "Alinea esta línea con las de su mismo bloque, siempre con múltiplos de 4 espacios.")
    if "expected ':'" in m:
        return ("Falta el símbolo `:` al final de la línea. Lo necesitan if, elif, else, for, while, def, class, try, except...",
                "Añade `:` al final de esa línea.")
    if "was never closed" in m:
        return ("Abriste un paréntesis, corchete o llave y nunca lo cerraste.",
                "Cuenta los ( ) [ ] { } de esta línea y de las siguientes: deben ir por parejas.")
    if "unmatched" in m:
        return ("Hay un paréntesis, corchete o llave de cierre que sobra.", "Borra el cierre de más o añade el de apertura que falta.")
    if "unterminated" in m and "string" in m:
        return ("Un texto empezó con comillas y no las cerraste.", "Cierra con el mismo tipo de comilla (\" o ') en la misma línea.")
    if "forgot a comma" in m:
        return ("Falta una coma entre dos elementos (en una lista, diccionario, llamada a función...).", "Añade la coma que falta.")
    if "maybe you meant '=='" in m or "cannot assign" in m:
        return ("Usas `=` (asignar) donde toca `==` (comparar), o asignas a algo que no es una variable.",
                "Para comparar: `==`. Para guardar un valor: `variable = valor`.")
    if "outside function" in m:
        return ("Has escrito `return` fuera de una función.", "Mételo dentro del `def` con sangría de 4 espacios.")
    if "f-string" in m:
        return ("Hay un problema dentro de las llaves `{}` del f-string.", "Dentro de { } solo va una expresión de Python; revisa comillas y llaves.")
    if "invalid syntax" in m or "invalid character" in m:
        return ("Python no entiende cómo está escrita esta línea. Suele ser: una coma, un `:` o un operador que falta/sobra, o un nombre mal escrito.",
                "Mira esta línea y también la anterior (a veces el fallo real está justo antes). Compara con el ejemplo de la lección.")
    return ("Hay un error de escritura (sintaxis) en el código.", "Revisa paréntesis, comillas, `:` y sangría en la línea indicada.")


def _atributo(e: AttributeError, nombres: set[str]) -> tuple[str, str]:
    obj = getattr(e, "obj", None)
    nombre = getattr(e, "name", None) or ""
    if isinstance(obj, types.ModuleType) and obj.__name__ == "ej":
        parecido = _cercano(nombre, nombres)
        extra = f" ¿Querías escribir `{parecido}`?" if parecido else ""
        return (f"Tu archivo no define `{nombre}`, y el corrector la busca con ese nombre exacto.{extra}",
                f"Crea `{nombre}` tal cual (mismas mayúsculas y guiones bajos) en tu ejercicio.")
    if obj is None:
        return (f"Intentas usar `.{nombre}` sobre `None`, es decir, sobre algo que está vacío.",
                "Suele ser que una variable aún vale `None` (falta rellenarla) o que tu función no hace `return`.")
    tipo = type(obj).__name__
    parecido = _cercano(nombre, dir(obj)) if obj is not None else None
    if parecido:
        return (f"Un valor de tipo `{tipo}` no tiene `.{nombre}`. Python no conoce ese método.",
                f"¿Querías usar `.{parecido}()`? Revisa la ortografía exacta.")
    return (f"Un valor de tipo `{tipo}` no tiene `.{nombre}`.",
            f"Comprueba que el valor es del tipo que crees. Para ver qué puede hacer: `dir(valor)`.")


def _nombre(e: NameError, nombres: set[str]) -> tuple[str, str]:
    nombre = getattr(e, "name", None) or (re.search(r"'(.+?)'", str(e)) or [None, ""])[1]
    if isinstance(e, UnboundLocalError):
        return (f"Usas `{nombre}` dentro de la función antes de darle valor.", f"Asígnale un valor a `{nombre}` antes de usarla.")
    parecido = _cercano(nombre, nombres | set(dir(builtins)))
    if parecido:
        return (f"Python no conoce el nombre `{nombre}`.", f"¿Querías escribir `{parecido}`? Revisa mayúsculas, guiones bajos y ortografía.")
    return (f"Python no conoce el nombre `{nombre}`: no lo has definido (o no lo has importado) antes de usarlo.",
            f"Si es un texto, ponlo entre comillas (\"{nombre}\"). Si es una variable, defínela antes. Si viene de una librería, añade su `import`.")


def _tipo(e: TypeError) -> tuple[str, str]:
    m = str(e)
    if "can only concatenate" in m:
        return ("Intentas sumar (+) un texto con algo que no es texto.", "Usa un f-string: f\"hola {valor}\", o convierte con `str(valor)`.")
    if m.startswith("unsupported operand"):
        return ("Estás mezclando tipos que no se pueden operar juntos (por ejemplo un texto con un número).",
                "Convierte con `int()`, `float()` o `str()` según lo que necesites.")
    if "positional argument" in m and ("takes" in m or "missing" in m):
        return ("El número de argumentos al llamar a la función no coincide con los parámetros que definiste.",
                "Compara la llamada con el `def`: cada parámetro sin valor por defecto necesita su argumento.")
    if "unexpected keyword argument" in m:
        return ("Pasas un argumento con un nombre que la función no tiene.", "Revisa el nombre exacto del parámetro en el `def`.")
    if "'NoneType'" in m:
        return ("Estás usando como valor real algo que es `None` (vacío).",
                "Suele ser una variable sin rellenar o una función a la que le falta `return`.")
    if "not callable" in m:
        return ("Pones paréntesis `()` detrás de algo que no es una función.", "Quita los paréntesis o comprueba que no has pisado el nombre de una función con una variable.")
    if "not subscriptable" in m:
        return ("Usas corchetes `[ ]` sobre algo que no es lista, diccionario ni texto.", "Comprueba qué tipo tiene el valor con `print(type(valor))`.")
    if "not iterable" in m:
        return ("Intentas recorrer con `for` algo que no es una colección.", "Debe ser una lista, tupla, dict, texto... Si es `None`, falta un `return`.")
    return ("Has usado un valor del tipo equivocado en esta operación.", "Mira el mensaje de Python: indica los tipos implicados. Usa `type(valor)` para comprobar.")


def explicar(e: BaseException, fuente: str = "") -> tuple[str, str]:
    """(qué significa, cómo arreglarlo)"""
    nombres = identificadores(fuente) if fuente else set()
    if isinstance(e, SyntaxError):
        return _sintaxis(e)
    if isinstance(e, NameError):
        return _nombre(e, nombres)
    if isinstance(e, AttributeError):
        return _atributo(e, nombres)
    if isinstance(e, TypeError):
        return _tipo(e)
    if isinstance(e, ZeroDivisionError):
        return ("Estás dividiendo entre cero.", "Comprueba el divisor antes de dividir (`if b == 0: ...`) o captura el error con try/except.")
    if isinstance(e, KeyError):
        return (f"La clave {e} no existe en el diccionario.", "Revisa que la clave esté escrita igual (mayúsculas incluidas) o usa `dic.get(clave)`.")
    if isinstance(e, IndexError):
        return ("Pides una posición que no existe en la lista (se empieza a contar en 0).", "Comprueba `len(lista)`; la última posición es `len(lista) - 1` o `-1`.")
    if isinstance(e, ModuleNotFoundError):
        return (f"No está instalada la librería `{e.name}`.", "Arranca con el Python del entorno: `.venv\\Scripts\\python web.py` (o `pip install -r requirements.txt`).")
    if isinstance(e, ImportError):
        return ("Estás importando un nombre que no existe en ese módulo.", "Revisa la ortografía del `from modulo import nombre`.")
    if isinstance(e, ValueError):
        if "invalid literal" in str(e):
            return ("Intentas convertir a número un texto que no lo es.", "Comprueba el texto antes de `int()` / `float()`, o captura `ValueError`.")
        return ("El valor tiene el tipo correcto pero no es válido para esa operación.", "Lee el mensaje de Python para ver qué valor molesta.")
    if isinstance(e, FileNotFoundError):
        return ("El archivo que intentas abrir no existe en esa ruta.", "Revisa el nombre y la ruta; usa `Path(...).exists()` para comprobarlo.")
    if isinstance(e, RecursionError):
        return ("Tu función se llama a sí misma sin parar.", "Añade una condición de salida, o usa un bucle.")
    if isinstance(e, NotImplementedError):
        return ("Esta parte aún no está escrita.", "Sustituye el `...` o el `raise NotImplementedError` por tu código.")
    if e.__class__.__name__ == "JSONDecodeError":
        return ("El texto no es un JSON válido.", "JSON exige comillas dobles, sin comas finales, y `true`/`false`/`null` en minúscula.")
    return ("Ha ocurrido un error al ejecutar tu código.", "Lee el mensaje de Python y mira la línea indicada.")


# ---------- localizar la línea del alumno ----------

def linea_alumno(e: BaseException, ruta: Path, fuente: str) -> dict | None:
    lineas = fuente.splitlines()
    if isinstance(e, SyntaxError) and e.lineno:
        n = e.lineno
        return {"linea": n, "codigo": lineas[n - 1].strip() if 0 < n <= len(lineas) else (e.text or "").strip()}
    destino = str(Path(ruta).resolve()).lower()
    encontrado = None
    for f in traceback.extract_tb(e.__traceback__):
        try:
            if str(Path(f.filename).resolve()).lower() == destino:
                encontrado = f
        except OSError:
            pass
    if encontrado:
        n = encontrado.lineno
        return {"linea": n, "codigo": lineas[n - 1].strip() if 0 < n <= len(lineas) else (encontrado.line or "")}
    return None


# ---------- fallos de aserción: qué esperaba el corrector ----------

def _evaluar(nodo: ast.AST, marco) -> str | None:
    try:
        valor = eval(compile(ast.Expression(nodo), "<assert>", "eval"), marco.f_globals, marco.f_locals)
    except Exception:
        return None
    if inspect.iscoroutine(valor):
        valor.close()
        return None
    texto = repr(valor)
    return (texto[:200] + "…") if len(texto) > 200 else texto


def detalle_asercion(e: AssertionError, ruta_tests: Path) -> dict:
    """Devuelve {'comprobacion', 'tu_valor', 'esperado', 'nombres'} a partir del `assert` fallido."""
    out = {"comprobacion": None, "tu_valor": None, "esperado": None, "nombres": []}
    marco = None
    linea = None
    destino = str(Path(ruta_tests).resolve()).lower()
    tb = e.__traceback__
    while tb:
        if str(Path(tb.tb_frame.f_code.co_filename).resolve()).lower() == destino:
            marco, linea = tb.tb_frame, tb.tb_lineno
        tb = tb.tb_next
    if not marco:
        return out
    try:
        texto = Path(ruta_tests).read_text(encoding="utf-8").splitlines()[linea - 1].strip()
    except OSError:
        return out
    if not texto.startswith("assert "):
        return out
    cuerpo = texto[len("assert "):]
    # quitamos el mensaje opcional tras la coma de nivel superior
    try:
        arbol = ast.parse(texto)
        prueba = arbol.body[0].test
        out["comprobacion"] = ast.unparse(prueba)
    except SyntaxError:
        out["comprobacion"] = cuerpo  # el assert ocupa varias líneas
        return out
    out["nombres"] = sorted(set(re.findall(r"\bej\.(\w+)", out["comprobacion"])))
    if isinstance(prueba, ast.BoolOp) and isinstance(prueba.op, ast.And):
        for parte in prueba.values:
            try:
                ok = eval(compile(ast.Expression(parte), "<assert>", "eval"), marco.f_globals, marco.f_locals)
            except Exception:
                continue
            if not ok:
                prueba = parte
                out["comprobacion"] = ast.unparse(parte)
                break
    if isinstance(prueba, ast.Compare) and len(prueba.ops) == 1 and isinstance(prueba.ops[0], ast.Eq):
        izq, der = prueba.left, prueba.comparators[0]
        usa_ej = lambda n: any(isinstance(x, ast.Name) and x.id == "ej" for x in ast.walk(n))
        if usa_ej(izq) and not usa_ej(der):
            out["tu_valor"], out["esperado"] = _evaluar(izq, marco), _evaluar(der, marco)
        elif usa_ej(der) and not usa_ej(izq):
            out["tu_valor"], out["esperado"] = _evaluar(der, marco), _evaluar(izq, marco)
    elif isinstance(prueba, ast.Call) and getattr(prueba.func, "id", "") == "isinstance" and len(prueba.args) == 2:
        valor = _evaluar(prueba.args[0], marco)
        try:
            real = eval(compile(ast.Expression(prueba.args[0]), "<assert>", "eval"), marco.f_globals, marco.f_locals)
            out["tu_valor"] = f"{valor}  (tipo {type(real).__name__})"
        except Exception:
            out["tu_valor"] = valor
        out["esperado"] = "tipo " + ast.unparse(prueba.args[1])
    return out
