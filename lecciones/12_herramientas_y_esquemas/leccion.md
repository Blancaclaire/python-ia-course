# Lección 12 · Herramientas (tools) y esquemas JSON

## Por qué importa para IA
Un modelo de lenguaje solo sabe hacer una cosa: **escribir texto**. No puede consultar el tiempo, sumar con total precisión, leer tu base de datos ni enviar un correo. Entonces, ¿cómo hacen los agentes para «hacer cosas»?

Con **herramientas** (*tools*). La idea es:

1. Tu programa le dice al modelo: «tienes disponibles estas herramientas, y así se usan».
2. El modelo, en vez de contestar con texto normal, contesta con un JSON que significa: «quiero llamar a la herramienta `sumar` con `{"a": 2, "b": 3}`».
3. **Tu programa** (no el modelo) ejecuta la función de Python `sumar(a=2, b=3)`.
4. Tu programa le devuelve el resultado (`5`) al modelo, que ya puede responder al usuario.

Esto se llama ***function calling*** (llamada a funciones) o *tool calling*. Y **MCP** (*Model Context Protocol*, lecciones 14 y 15) no es más que una forma estándar de ofrecer herramientas a cualquier modelo. Hoy vas a construir a mano las dos piezas clave: **describir** una herramienta y **ejecutarla**.

## La analogía: el jefe que no puede salir del despacho
Imagina un jefe muy listo (el modelo) que **no puede salir de su despacho**, y un ayudante (tu programa) que sí puede.

- En la puerta hay un **menú de encargos** colgado: «*sumar*: suma dos enteros; necesito `a` (número entero) y `b` (número entero)». Ese menú es el **esquema**.
- El jefe pasa una nota por debajo de la puerta: «*sumar*, con a=2 y b=3». Esa nota es la **llamada a la herramienta**.
- El ayudante hace el encargo y devuelve otra nota con el resultado: «5».
- Si el jefe pide algo que no está en el menú, o con datos que no encajan, el ayudante **no se desmaya**: le devuelve una nota diciendo qué ha fallado, para que el jefe lo corrija.

Si el menú está mal escrito (falta un dato, el tipo es incorrecto, no se entiende para qué sirve), el jefe pedirá cosas absurdas. Por eso el esquema es tan importante.

## Palabras nuevas
- **Herramienta** (*tool*): una función de tu programa que el modelo puede pedir que ejecutes.
- **Esquema** (*schema*): una descripción, en JSON, de **qué datos acepta** algo y de qué tipo son.
- **JSON Schema**: el estándar más usado para escribir esos esquemas. Es el que usan OpenAI, Anthropic y MCP.
- **Firma** (*signature*) de una función: su nombre y sus parámetros, con sus tipos y valores por defecto. Lo que va en la línea `def ...`.
- **Anotación de tipo** (*type hint*): lo de `: int` o `-> str` que ves en las firmas. Python no las obliga, pero sirven como documentación y se pueden leer desde el código.
- **Docstring**: el texto entre triples comillas justo debajo del `def`, que explica qué hace la función.
- **Introspección**: la capacidad de un programa de **examinarse a sí mismo**, por ejemplo, de leer la firma o el docstring de una función.

## Qué es un JSON Schema
Un JSON Schema es un diccionario (en JSON) que describe **cómo deben ser unos datos**. Por ejemplo, este describe «un objeto con un campo `edad` que es un número entero y es obligatorio»:

```json
{"type": "object",
 "properties": {"edad": {"type": "integer"}},
 "required": ["edad"]}
```

- `"type": "object"`: los datos son un objeto JSON (lo que en Python es un `dict`).
- `"properties"`: qué campos tiene ese objeto, y de qué tipo es cada uno.
- `"required"`: la lista de campos **obligatorios**. Los que no aparecen aquí son opcionales.

Los nombres de tipos de JSON no son los de Python. Esta es la traducción que usaremos (es el diccionario `TIPOS_JSON` de tu ejercicio):

| Python | JSON Schema | Ejemplo |
|---|---|---|
| `int` | `"integer"` | `42` |
| `float` | `"number"` | `3.14` |
| `str` | `"string"` | `"hola"` |
| `bool` | `"boolean"` | `true` / `false` |
| `list` | `"array"` | `[1, 2, 3]` |
| `dict` | `"object"` | `{"a": 1}` |

## El esquema de una herramienta
Para describir una herramienta se envuelve ese JSON Schema con su nombre y una descripción:

```json
{"name": "sumar",
 "description": "Suma dos enteros.",
 "parameters": {"type": "object",
                "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}},
                "required": ["a"]}}
```

- `"name"`: el nombre con el que el modelo pedirá la herramienta.
- `"description"`: para qué sirve. **El modelo lee esto para decidir cuándo usarla**, así que debe ser claro.
- `"parameters"`: el JSON Schema de los argumentos.

¿Por qué lo necesita el modelo? Porque **no ve tu código**. Solo ve este JSON. Sin él no sabría que la herramienta existe, ni cómo se llaman sus parámetros, ni si `a` es un número o un texto.

## Generar el esquema automáticamente
Escribir ese JSON a mano para cada función es pesado y fácil de equivocar. Pero fíjate: **toda esa información ya está en la propia función**:

```python
def sumar(a: int, b: int = 0) -> int:
    """Suma dos enteros."""
    return a + b
```

| Dato del esquema | De dónde sale |
|---|---|
| `"name": "sumar"` | El nombre de la función |
| `"description": "Suma dos enteros."` | El docstring |
| `"a": {"type": "integer"}` | El parámetro `a` y su anotación `int` |
| `"required": ["a"]` | `a` no tiene valor por defecto; `b` sí (`= 0`), así que es opcional |

Eso es exactamente lo que hacen por dentro MCP (`@mcp.tool()`), FastAPI, Pydantic AI o LangChain: leen tu función y generan el esquema. Ahora vas a ver cómo.

## Introspección con inspect y typing
Python trae dos módulos para «mirar dentro» de una función: `inspect` y `typing`.

### El nombre: __name__
```python
sumar.__name__          # -> 'sumar'
```

Cada función guarda su nombre en el atributo especial `__name__` (dos guiones bajos a cada lado). Sin paréntesis: no estás llamando a la función, solo consultando un dato suyo.

### El docstring: inspect.getdoc
```python
import inspect

inspect.getdoc(sumar)   # -> 'Suma dos enteros.'
```

Devuelve el docstring ya limpio (sin espacios sobrantes al principio de cada línea). Si la función no tiene docstring, devuelve `None`.

### Los parámetros: inspect.signature
```python
firma = inspect.signature(sumar)
print(firma)                       # -> (a: int, b: int = 0) -> int

firma.parameters                   # un "diccionario" {nombre: Parameter}, en el orden de la firma
for nombre, parametro in firma.parameters.items():
    print(nombre, parametro.default)
# -> a <class 'inspect._empty'>
# -> b 0
```

- `inspect.signature(funcion)` devuelve la firma.
- `.parameters` se recorre como un diccionario con `.items()` (lección 3): la clave es el **nombre** del parámetro y el valor un objeto `Parameter` con información sobre él.
- `parametro.default` es su valor por defecto. Si **no tiene**, vale un objeto especial: `inspect.Parameter.empty` («vacío»).

Así se sabe si un parámetro es obligatorio:

```python
for nombre, parametro in inspect.signature(sumar).parameters.items():
    obligatorio = parametro.default is inspect.Parameter.empty
    print(nombre, obligatorio)
# -> a True
# -> b False
```

Usamos `is` y no `==` porque se compara con un objeto especial único (igual que se hace `x is None`).

### Los tipos: get_type_hints
```python
from typing import get_type_hints

get_type_hints(sumar)          # -> {'a': <class 'int'>, 'b': <class 'int'>, 'return': <class 'int'>}
get_type_hints(sumar)["a"]     # -> <class 'int'>
```

Devuelve un diccionario `{nombre_parametro: tipo}`. Incluye también la clave `"return"` (el tipo que devuelve), que **no** es un parámetro. Si un parámetro no tiene anotación, simplemente no aparece; por eso es buena idea leerlo con `.get(nombre, str)`, que devuelve `str` si no está.

### Traducir el tipo con un diccionario
Los tipos de Python (`int`, `str`...) son valores normales, así que pueden ser **claves** de un diccionario:

```python
COLORES = {"rojo": "#ff0000", "verde": "#00ff00"}
COLORES.get("rojo", "#000000")      # -> '#ff0000'
COLORES.get("morado", "#000000")    # -> '#000000'   (no está: valor por defecto)

TIPOS_JSON = {int: "integer", str: "string"}
TIPOS_JSON.get(int, "string")       # -> 'integer'
TIPOS_JSON.get(object, "string")    # -> 'string'
```

## Ejecutar lo que pide el modelo
Cuando el modelo pide una herramienta, te llega su **nombre** (un texto) y sus **argumentos** (un diccionario). Lo normal es tener un diccionario con tus herramientas, `{nombre: función}`, como hiciste con los decoradores en la lección 8:

```python
herramientas = {"sumar": sumar}
funcion = herramientas["sumar"]       # -> la función sumar (sin ejecutar)
funcion(2, 3)                         # -> 5
```

### Desempaquetar un diccionario con **
Los argumentos llegan como `{"a": 2, "b": 3}`. Para pasárselos a la función, el doble asterisco `**` convierte un diccionario en **argumentos con nombre**:

```python
argumentos = {"a": 2, "b": 3}
sumar(**argumentos)          # -> 5    (es lo mismo que sumar(a=2, b=3))
sumar(**{"a": 10})           # -> 10   (b usa su valor por defecto)
```

Es el primo del `*` de la lección 9: `*` desempaqueta una lista en argumentos sueltos; `**` desempaqueta un diccionario en argumentos con nombre.

### Devolver los errores como datos
El modelo se equivoca: a veces inventa una herramienta que no existe o pasa argumentos con otro nombre. Si tu programa se rompe con una excepción, el agente entero se cae. Lo correcto es **capturar el error y devolverlo como un dato** (un diccionario `{"error": ...}`), para que el modelo lo lea y lo intente de nuevo (lección 6):

```python
try:
    resultado = sumar(**{"z": 1})
except Exception as e:
    resultado = {"error": str(e)}
print(resultado)   # -> {'error': "sumar() got an unexpected keyword argument 'z'"}
```

`str(e)` convierte la excepción en su mensaje de texto.

## Errores típicos
**1. Argumento con un nombre que la función no tiene:**

```
TypeError: sumar() got an unexpected keyword argument 'z'
```

El diccionario traía una clave (`z`) que no es ningún parámetro de la función.

**2. Falta un argumento obligatorio:**

```
TypeError: sumar() missing 1 required positional argument: 'a'
```

El diccionario no traía `a`, y `a` no tiene valor por defecto.

**3. Olvidar los `**`:** escribir `funcion(argumentos)` pasa el diccionario entero como **primer** argumento. Con `sumar` acabaría en:

```
TypeError: unsupported operand type(s) for +: 'dict' and 'int'
```

Significa que intentó sumar un diccionario (`a` = el dict entero) con un número (`b` = 0).

**4. Acceder a una herramienta que no existe con corchetes:**

```
KeyError: 'nada'
```

Comprueba antes con `if nombre not in herramientas:`.

**5. Usar `TIPOS_JSON[tipo]` en vez de `.get(...)`** con un tipo que no está:

```
KeyError: <class 'object'>
```

`.get(tipo, "string")` devuelve `"string"` en lugar de fallar.

**6. Comprobar «obligatorio» con `parametro.default is None`.** Un parámetro con `= None` tiene valor por defecto (es opcional), y uno sin valor por defecto **no** tiene `None`, tiene `inspect.Parameter.empty`. Usa `is inspect.Parameter.empty`.

**7. Recorrer `get_type_hints(...)` para sacar los parámetros.** Incluye la clave `"return"`, que se colaría como si fuera un parámetro. Recorre `inspect.signature(funcion).parameters` y usa los tipos solo para consultar.

**8. Llamar a la función al pedir su nombre:** `funcion().__name__` ejecuta la función (y falla si necesita argumentos). Es `funcion.__name__`, sin paréntesis.

---
## Tu ejercicio, paso a paso
Abre `ejercicio.py`. Arriba está el diccionario `TIPOS_JSON` (no lo cambies). Tienes que completar **tres funciones**. Los tests las prueban con funciones de ejemplo como `sumar(a: int, b: int = 0) -> int` y `buscar(consulta: str, limite: int, exacto: bool = False, tags: list = None) -> list`.

### Tarea 1 · tipo_json(tipo)
**Qué pide:** traducir un tipo de Python a su nombre en JSON Schema usando `TIPOS_JSON`. Si el tipo no está en el diccionario, devolver `"string"`.

- `tipo_json(int)` -> `"integer"`
- `tipo_json(bool)` -> `"boolean"`
- `tipo_json(object)` -> `"string"` (no está en el diccionario)

**Conceptos:** `.get(clave, valor_por_defecto)` de los diccionarios. Es una sola línea.

**Ejemplo parecido (no es la solución):**

```python
EMOJIS = {"feliz": "😀", "triste": "😢"}

def emoji(estado: str) -> str:
    return EMOJIS.get(estado, "😐")

emoji("feliz")      # -> '😀'
emoji("cansado")    # -> '😐'
```

### Tarea 2 · esquema_de_funcion(funcion)
**Qué pide:** recibir una función y devolver su esquema de herramienta, con esta forma exacta:

```python
{"name": ...,                      # nombre de la función
 "description": ...,               # su docstring
 "parameters": {"type": "object",
                "properties": {...},   # {nombre_param: {"type": tipo_json}}
                "required": [...]}}    # parámetros SIN valor por defecto, en orden
```

- Con `sumar` -> `{"name": "sumar", "description": "Suma dos enteros.", "parameters": {"type": "object", "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}}, "required": ["a"]}}`
- Con `buscar` -> `"properties"` incluye `"consulta": {"type": "string"}`, `"limite": {"type": "integer"}`, `"exacto": {"type": "boolean"}`... y `"required"` es `["consulta", "limite"]`.

**Conceptos:** `funcion.__name__`, `inspect.getdoc(funcion)`, `get_type_hints(funcion)`, recorrer `inspect.signature(funcion).parameters.items()`, tu `tipo_json` de la tarea 1, y `parametro.default is inspect.Parameter.empty`.

**Plan sugerido:**

1. Guarda los tipos: `get_type_hints(funcion)` en una variable.
2. Crea un diccionario vacío para las propiedades y una lista vacía para los obligatorios.
3. Recorre los parámetros de la firma. Para cada uno, añade su entrada a propiedades (con el tipo traducido) y, si no tiene valor por defecto, añade su nombre a obligatorios.
4. Devuelve el diccionario final con `name`, `description` y `parameters`.

**Ejemplo parecido (no es la solución):** esta función describe una función con otro formato, una ficha de texto por parámetro:

```python
def ficha(funcion) -> dict:
    tipos = get_type_hints(funcion)
    campos = []
    opcionales = []
    for nombre, p in inspect.signature(funcion).parameters.items():
        campos.append(f"{nombre}: {tipos.get(nombre, str).__name__}")
        if p.default is not inspect.Parameter.empty:
            opcionales.append(nombre)
    return {"funcion": funcion.__name__, "campos": campos, "opcionales": opcionales}

ficha(sumar)   # -> {'funcion': 'sumar', 'campos': ['a: int', 'b: int'], 'opcionales': ['b']}
```

### Tarea 3 · ejecutar_llamada(herramientas, nombre, argumentos)
**Qué pide:** ejecutar la herramienta que pide el modelo. `herramientas` es un diccionario `{nombre: función}`.

- Si `nombre` no está en `herramientas` -> devolver `{"error": "Herramienta desconocida: <nombre>"}` (con el nombre real).
- Si está, ejecutarla con los argumentos desempaquetados (`**`) y devolver su resultado.
- Si al ejecutarla salta cualquier excepción -> devolver `{"error": <mensaje de la excepción>}`.

Ejemplos con `h = {"sumar": sumar}`:

- `ejecutar_llamada(h, "sumar", {"a": 2, "b": 3})` -> `5`
- `ejecutar_llamada(h, "nada", {})` -> `{"error": "Herramienta desconocida: nada"}`
- `ejecutar_llamada(h, "sumar", {"z": 1})` -> `{"error": "sumar() got an unexpected keyword argument 'z'"}`

**Conceptos:** `in` para comprobar claves, `**` para desempaquetar, `try / except Exception as e` y `str(e)`.

**Ejemplo parecido (no es la solución):**

```python
def pulsar_boton(botones: dict, boton: str, ajustes: dict) -> str:
    accion = botones.get(boton)
    if accion is None:
        return f"El botón {boton} no existe"
    try:
        return f"OK: {accion(**ajustes)}"
    except TypeError as e:
        return f"Ajustes incorrectos ({e})"
```

Fíjate en las diferencias con lo que te piden: allí los errores se devuelven como **diccionario** `{"error": ...}`, el resultado correcto se devuelve **tal cual** (sin adornos) y hay que capturar **cualquier** excepción, no solo `TypeError`.

Cuando termines, comprueba tu trabajo con:

```
python aprender.py comprobar 12
```
