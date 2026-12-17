# Lección 5 · Ficheros, JSON, módulos y variables de entorno

Hasta ahora todo lo que hacía tu programa vivía en la memoria del ordenador: en cuanto el programa terminaba, las variables desaparecían. En esta lección vas a aprender a que tu programa **hable con el mundo exterior**: guardar y leer ficheros, entender el formato JSON (el idioma con el que se comunican casi todas las APIs), leer secretos como las claves API sin escribirlos en el código y usar código de otros archivos y librerías.

## Por qué importa para IA

Piensa en lo que hace un agente de IA en el día a día:

- Envía tu pregunta a un modelo (OpenAI, Claude...) y recibe la respuesta. Esa respuesta llega en **JSON**.
- Para poder llamar al modelo necesita una **clave API** (una contraseña larga). Esa clave **nunca** se escribe en el código: se lee de una **variable de entorno**.
- Muchas herramientas de un agente consisten en leer o escribir **ficheros**: guardar notas, leer documentos, cargar configuración.
- Un servidor MCP usa librerías que otros han escrito (`mcp`, `httpx`...). Se instalan con `pip` y se usan con `import`.

Todo eso es lo que vas a ver aquí. Es la «fontanería» que hay debajo de cualquier herramienta de IA.

## Vocabulario de la lección

| Palabra | Qué significa |
|---|---|
| fichero (o archivo) | Un trozo de información guardado en el disco con un nombre, por ejemplo `notas.txt`. Sigue ahí aunque apagues el ordenador. |
| carpeta (o directorio) | Un «cajón» que contiene ficheros y otras carpetas. |
| ruta (*path*) | La «dirección» de un fichero: por qué carpetas hay que pasar para llegar a él, por ejemplo `datos/notas.txt`. |
| módulo | Un archivo `.py` con código que puedes reutilizar desde otro archivo. |
| librería (o paquete) | Uno o varios módulos que alguien ha publicado para que otros los usen, como `json` o `mcp`. |
| `import` | La instrucción que trae un módulo a tu programa para poder usarlo. |
| JSON | Un formato de texto para representar datos (diccionarios, listas, números, textos). Lo entienden todos los lenguajes. |
| serializar | Convertir un dato de Python (un dict, una lista) en texto para guardarlo o enviarlo. |
| deserializar | Lo contrario: convertir texto de vuelta en un dato de Python. |
| variable de entorno | Un valor con nombre que el sistema operativo le pasa a tu programa desde fuera, como `OPENAI_API_KEY`. |
| codificación (*encoding*) | La regla para convertir letras en bytes en el disco. Usaremos siempre `utf-8`, que admite tildes, la ñ y emojis. |

## Primero: importar cosas (módulos e `import`)

Python trae de serie muchas herramientas, pero no todas están cargadas desde el principio. Están guardadas en **módulos**, como herramientas en cajas dentro de un almacén. Con `import` vas al almacén y traes la caja que necesitas.

*Analogía:* tu cocina tiene lo básico a mano (sal, aceite). Si quieres hacer pan, bajas al trastero a por la panificadora. `import` es «bajar al trastero».

Hay dos formas de importar:

```python
import json                  # traes la caja entera
json.dumps({"a": 1})         # -> '{"a": 1}'   (usas: caja.herramienta)

from pathlib import Path     # sacas de la caja solo una herramienta
Path("notas.txt")            # -> la usas directamente, sin "pathlib." delante
```

- `import json`: después escribes `json.algo(...)`. El nombre del módulo va delante, con un punto.
- `from pathlib import Path`: después escribes solo `Path(...)`.

Los `import` se ponen siempre **al principio del archivo**. En tu ejercicio ya están puestos: `import json`, `import os` y `from pathlib import Path`.

## Rutas con `pathlib`: la dirección de un fichero

Para leer o escribir un fichero primero tienes que decir **dónde está**. Eso es una **ruta**. En Python moderno las rutas se manejan con `Path`, que viene del módulo `pathlib` (de la librería estándar, es decir, viene con Python sin instalar nada).

*Analogía:* una ruta es como una dirección postal: «calle Mayor, portal 3, piso 2». Una ruta dice «carpeta `datos`, dentro el fichero `notas.txt`».

```python
from pathlib import Path

ruta = Path("datos") / "notas.txt"
print(ruta)            # -> datos\notas.txt   (en Windows; en Mac/Linux: datos/notas.txt)
ruta.name              # -> 'notas.txt'        (solo el nombre del fichero)
ruta.suffix            # -> '.txt'             (la extensión)
ruta.parent            # -> Path('datos')      (la carpeta que lo contiene)
ruta.exists()          # -> False              (¿existe ya en el disco?)
```

Fíjate en el `/` entre `Path("datos")` y `"notas.txt"`: aquí **no** es una división, sino «une estas dos partes de la ruta». Así no tienes que preocuparte de si el sistema usa `\` (Windows) o `/` (Mac y Linux).

También puedes crear un `Path` a partir de un texto que ya tengas en una variable. Esto lo harás mucho en el ejercicio, porque las funciones reciben la ruta como texto (`str`):

```python
texto_ruta = "informes/2024/enero.txt"   # un str normal
ruta = Path(texto_ruta)                  # ahora es un Path, con todos sus métodos
ruta.parent                              # -> Path('informes/2024')
```

Un **método** es una función que «pertenece» a un objeto y se llama con un punto: `ruta.exists()`. Ya los usaste con textos (`"hola".upper()`) y listas (`lista.append(3)`).

## Escribir y leer ficheros de texto

Con un `Path` en la mano, escribir y leer es una línea:

```python
from pathlib import Path

ruta = Path("saludo.txt")
ruta.write_text("hola\nmundo", encoding="utf-8")   # crea (o sobrescribe) el fichero
texto = ruta.read_text(encoding="utf-8")           # lee TODO el contenido como un str
print(texto)
# hola
# mundo
texto                                              # -> 'hola\nmundo'
```

- `write_text(texto, encoding="utf-8")` guarda un `str` en el fichero. Si ya existía, **lo reemplaza entero**.
- `read_text(encoding="utf-8")` devuelve todo el contenido del fichero como **un solo** `str`.
- `\n` dentro de un texto significa «salto de línea».

**Pon siempre `encoding="utf-8"`.** En Windows, si no lo pones, Python usa otra codificación antigua y las tildes y la ñ salen rotas (`canciÃ³n` en vez de `canción`) o el programa falla al leer.

### Crear carpetas que no existen

`write_text` **no crea carpetas**. Si intentas escribir en `datos/notas.txt` y la carpeta `datos` no existe, falla. Antes hay que crearla:

```python
ruta = Path("datos") / "2024" / "notas.txt"
ruta.parent.mkdir(parents=True, exist_ok=True)   # crea datos/ y datos/2024/
ruta.write_text("apunte", encoding="utf-8")       # ahora sí funciona
```

- `ruta.parent` es la carpeta donde irá el fichero (`datos/2024`).
- `.mkdir(...)` significa *make directory*, «crea la carpeta».
- `parents=True`: crea también las carpetas intermedias (`datos` y luego `2024`). Sin esto, solo crea la última y falla si la anterior no existe.
- `exist_ok=True`: si la carpeta ya existe, no pasa nada. Sin esto, la segunda vez daría error.

*Analogía:* antes de guardar un papel en «Archivador / 2024 / Enero» te aseguras de que existen el archivador y las carpetas; si ya están, no haces nada.

### Partir un texto en palabras

Esto lo viste con textos, pero lo repasamos porque lo usarás en el ejercicio. `.split()` sin nada entre los paréntesis corta un texto por **cualquier** espacio en blanco (espacios, tabuladores, saltos de línea), y no le importa si hay varios seguidos:

```python
"el gato   negro\nduerme".split()     # -> ['el', 'gato', 'negro', 'duerme']
len(["el", "gato", "negro"])           # -> 3
```

## JSON: el idioma común de las APIs

**JSON** (se pronuncia «yeison») es un formato de **texto** para representar datos. Se parece muchísimo a los diccionarios y listas de Python:

```
{
  "nombre": "Ana",
  "edad": 30,
  "aficiones": ["leer", "IA"],
  "activa": true,
  "jefe": null
}
```

*Analogía:* JSON es como el inglés en un aeropuerto internacional. Python, JavaScript, Java... cada uno «piensa» en su idioma, pero cuando tienen que intercambiar datos, todos hablan JSON.

¿Por qué importa en IA? Cuando le pides algo a OpenAI o a Claude, tu programa envía un JSON y recibe otro JSON. Cuando el modelo decide usar una herramienta, te dice qué herramienta y con qué argumentos... en JSON. MCP, el protocolo de los servidores de herramientas, también funciona enviando JSON.

Diferencias pequeñas entre JSON y Python:

| En JSON | En Python |
|---|---|
| `{"a": 1}` objeto | `{"a": 1}` dict |
| `[1, 2]` array | `[1, 2]` list |
| `"texto"` (siempre comillas **dobles**) | `"texto"` o `'texto'` |
| `true` / `false` | `True` / `False` |
| `null` | `None` |

### De Python a texto JSON: `json.dumps`

`dumps` viene de *dump string*, «vuelca a texto». Recibe un dato de Python y devuelve un `str` con el JSON. A esto se le llama **serializar**.

```python
import json

datos = {"nombre": "Ana", "ciudad": "Cádiz", "activa": True}

json.dumps(datos)
# -> '{"nombre": "Ana", "ciudad": "C\\u00e1diz", "activa": true}'

json.dumps(datos, ensure_ascii=False)
# -> '{"nombre": "Ana", "ciudad": "Cádiz", "activa": true}'

print(json.dumps(datos, indent=2, ensure_ascii=False))
# {
#   "nombre": "Ana",
#   "ciudad": "Cádiz",
#   "activa": true
# }
```

- `indent=2`: pone cada dato en su línea con 2 espacios de sangría. Es para que **una persona** lo pueda leer cómodamente.
- `ensure_ascii=False`: deja las tildes y la ñ tal cual. Sin esto, `á` se convierte en el código raro `\u00e1`. Sigue siendo JSON válido, pero ilegible para humanos.

### De texto JSON a Python: `json.loads`

`loads` viene de *load string*, «carga desde texto». Recibe un `str` con JSON y devuelve el dato de Python. A esto se le llama **deserializar**.

```python
texto = '{"modelo": "gpt-4o", "temperatura": 0.2, "stream": false}'
config = json.loads(texto)
config                    # -> {'modelo': 'gpt-4o', 'temperatura': 0.2, 'stream': False}
type(config)              # -> <class 'dict'>
config["modelo"]          # -> 'gpt-4o'
```

Truco para recordarlo: la **s** final de `dumps` y `loads` es de *string* (texto). Trabajan con textos, no con ficheros.

### JSON + ficheros = guardar datos para la próxima vez

Como `dumps` da un texto y `write_text` guarda un texto, se combinan perfectamente:

```python
import json
from pathlib import Path

ruta = Path("config.json")

# Guardar: dict -> texto JSON -> fichero
texto = json.dumps({"tema": "oscuro"}, indent=2, ensure_ascii=False)
ruta.write_text(texto, encoding="utf-8")

# Cargar: fichero -> texto JSON -> dict
texto_leido = ruta.read_text(encoding="utf-8")   # -> '{\n  "tema": "oscuro"\n}'
de_vuelta = json.loads(texto_leido)               # -> {'tema': 'oscuro'}
```

*Analogía:* `dumps` es fotografiar tus apuntes; `write_text` es guardar la foto en el álbum. Al revés: `read_text` saca la foto del álbum y `loads` la vuelve a convertir en apuntes con los que trabajar.

## Variables de entorno: dónde viven los secretos

Para hablar con un modelo de IA necesitas una **clave API**: un texto largo tipo `sk-abc123...` que funciona como una contraseña y por el que te cobran. Si la escribes dentro de tu código y subes el código a internet (GitHub), cualquiera puede copiarla y gastar tu dinero. Ocurre muchísimo.

La solución: la clave no va en el código, va en una **variable de entorno**. El sistema operativo guarda pares «nombre = valor» y se los pasa a cada programa que arranca. Tu programa los consulta por su nombre.

*Analogía:* en vez de escribir la combinación de la caja fuerte en la puerta, el empleado la pregunta en recepción cuando llega. El código dice «pregunta por `OPENAI_API_KEY`», pero el valor no está escrito en él.

En Python se leen con el módulo `os` (*operating system*, sistema operativo):

```python
import os

os.environ.get("OPENAI_API_KEY")            # -> 'sk-...' si existe, None si no existe
os.environ.get("MODELO", "gpt-4o")          # -> el valor de MODELO, o 'gpt-4o' si no existe
os.environ["OPENAI_API_KEY"]                # -> el valor, pero si no existe da KeyError
```

`os.environ` se comporta como un **diccionario**. Por eso funciona `.get(clave, valor_por_defecto)` exactamente igual que con un dict normal: devuelve el valor si la clave existe y, si no, el valor por defecto (o `None` si no le das ninguno).

```python
persona = {"nombre": "Ana"}
persona.get("nombre")          # -> 'Ana'
persona.get("edad")            # -> None
persona.get("edad", 0)         # -> 0
```

Para crear una variable de entorno en la terminal de Windows (PowerShell), solo para esa ventana:

```
$env:MODELO = "gpt-4o-mini"
```

### El fichero `.env`

En tu ordenador es cómodo guardar todas las claves en un fichero llamado `.env`, en la carpeta del proyecto:

```
OPENAI_API_KEY=sk-abc123...
MODELO=gpt-4o-mini
```

Y cargarlo al empezar el programa con la librería `python-dotenv`:

```python
from dotenv import load_dotenv
load_dotenv()                          # lee .env y mete sus valores en os.environ
clave = os.environ.get("OPENAI_API_KEY")
```

**Muy importante:** el `.env` **nunca** se sube a git. Se añade una línea `.env` al fichero `.gitignore` para que git lo ignore.

## Módulos propios y `if __name__ == "__main__":`

Cualquier archivo `.py` tuyo es un módulo. Si tienes `utilidades.py` con una función `saludar`, desde otro archivo de la misma carpeta puedes hacer:

```python
from utilidades import saludar     # sin el ".py"
saludar("Ana")
```

Así se trocea un proyecto grande: un archivo para las herramientas, otro para la conexión a la base de datos, otro para el agente...

Al importar un archivo, Python **ejecuta todo su código**. Si ese archivo tenía un `print` o arrancaba un servidor «suelto», se ejecutaría al importarlo, y eso no suele interesar. Para evitarlo se usa este truco al final del archivo:

```python
def main():
    print("Arrancando el servidor...")

if __name__ == "__main__":
    main()
```

- `__name__` es una variable que Python rellena solo. Vale `"__main__"` si lanzaste **este** archivo directamente (`python servidor.py`), y vale el nombre del módulo (`"servidor"`) si otro archivo lo importó.
- Traducción: «ejecuta `main()` solo si me han lanzado directamente, no si me han importado».

Lo verás al final de todos los servidores MCP.

## Entornos virtuales y `pip`

Las librerías que no vienen con Python (como `mcp`, `openai` o `python-dotenv`) se instalan con **pip**, el instalador de paquetes de Python. Para que cada proyecto tenga sus propias librerías sin mezclarse con las de otros proyectos, se usa un **entorno virtual** (*virtual environment*, o *venv*): una carpeta, normalmente llamada `.venv`, con una copia de Python y sus librerías solo para ese proyecto.

*Analogía:* cada proyecto tiene su propia caja de herramientas. Si un proyecto necesita la versión 1 de una llave y otro la versión 2, no se pelean.

Comandos típicos en la terminal (no en Python):

```
python -m venv .venv                 # crea el entorno virtual en la carpeta .venv
.venv\Scripts\activate               # lo activa (Windows)
source .venv/bin/activate            # lo activa (Mac/Linux)
pip install mcp httpx                # instala librerías
pip install -r requirements.txt      # instala todas las del fichero requirements.txt
```

`requirements.txt` es un fichero de texto con la lista de librerías que necesita el proyecto, una por línea. Así, otra persona puede instalarlo todo con un solo comando. (Existe una alternativa moderna y más rápida llamada `uv`, que hace lo mismo.)

## Errores típicos

| Mensaje de Python | Qué significa y cómo arreglarlo |
|---|---|
| `FileNotFoundError: [Errno 2] No such file or directory: 'datos/notas.txt'` | Intentas leer un fichero que no existe, o escribir en una carpeta que no existe. Revisa la ruta y, al escribir, crea antes la carpeta con `ruta.parent.mkdir(parents=True, exist_ok=True)`. |
| `AttributeError: 'str' object has no attribute 'read_text'` | Llamaste a `.read_text()` sobre un texto normal. Primero conviértelo: `Path(ruta).read_text(...)`. |
| `json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)` | El texto no es JSON válido. Muy común: usar comillas simples (`{'a': 1}`) en vez de dobles, o un texto cortado. |
| `TypeError: the JSON object must be str, bytes or bytearray, not dict` | Le pasaste a `json.loads` algo que ya era un dict. `loads` espera un **texto**. Quizá querías `dumps`. |
| `TypeError: Object of type set is not JSON serializable` | Intentas convertir a JSON algo que JSON no conoce (un `set`, un objeto propio...). Conviértelo antes en lista o dict. |
| `KeyError: 'OPENAI_API_KEY'` | Usaste `os.environ["..."]` y esa variable no existe. Usa `os.environ.get(...)` si puede faltar, o crea la variable. |
| `ModuleNotFoundError: No module named 'dotenv'` | La librería no está instalada en tu entorno virtual (o no lo activaste). Activa el `.venv` y haz `pip install python-dotenv`. |
| Ves `canciÃ³n` o `\u00f3` en vez de `canción` | Falta `encoding="utf-8"` al leer/escribir, o falta `ensure_ascii=False` en `json.dumps`. |

Otros despistes frecuentes:

- Confundir `dumps`/`loads` (trabajan con **textos**) con escribir/leer **ficheros** (`write_text`/`read_text`). Para un fichero JSON necesitas los dos pasos.
- Olvidar el `return` en una función que lee algo: la función lo lee... y devuelve `None`.
- Escribir la clave API en el código «solo para probar» y subirla a GitHub.

## Tu ejercicio, paso a paso

Abre `ejercicio.py`. Tiene cuatro funciones con `...` dentro (el `...` significa «aquí falta código»). Sustituye cada `...` por tu código. Cuando creas que lo tienes, ejecuta:

`python aprender.py comprobar 5`

### Tarea 1 · `guardar_json(datos, ruta)`

**Qué pide:** recibe un diccionario y una ruta (como texto) y guarda el diccionario en ese fichero en formato JSON bonito (`indent=2`) y con tildes legibles (`ensure_ascii=False`). Si las carpetas de la ruta no existen, debe crearlas. No tiene que devolver nada.

**Conceptos:** `Path(...)`, `.parent.mkdir(parents=True, exist_ok=True)`, `json.dumps(...)`, `.write_text(..., encoding="utf-8")`.

**Ejemplo parecido (pero distinto):** una función que guarda una lista de tareas como texto plano, una por línea:

```python
def guardar_tareas(tareas: list, ruta: str) -> None:
    destino = Path(ruta)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text("\n".join(tareas), encoding="utf-8")

guardar_tareas(["comprar pan", "estudiar"], "pendientes/hoy.txt")
# crea la carpeta pendientes/ y dentro hoy.txt con dos líneas
```

Tu función es igual de estructura, pero en vez de unir con `"\n".join(...)` tienes que convertir el dict en JSON.

### Tarea 2 · `cargar_json(ruta)`

**Qué pide:** lo contrario de la anterior. Lee el fichero de esa ruta, que contiene JSON, y **devuelve** el diccionario.

**Conceptos:** `Path(ruta).read_text(encoding="utf-8")` y `json.loads(...)`. No olvides el `return`.

**Ejemplo parecido:** leer un fichero de tareas y devolverlo como lista:

```python
def cargar_tareas(ruta: str) -> list:
    texto = Path(ruta).read_text(encoding="utf-8")   # -> 'comprar pan\nestudiar'
    return texto.splitlines()                         # -> ['comprar pan', 'estudiar']
```

La comprobación hará esto: guardar un dict con tu tarea 1, cargarlo con tu tarea 2 y verificar que sale **exactamente** el mismo dict.

### Tarea 3 · `leer_variable(nombre, por_defecto=None)`

**Qué pide:** devolver el valor de la variable de entorno llamada `nombre`. Si no existe, devolver `por_defecto` (que, si nadie lo indica, vale `None`).

**Conceptos:** `os.environ` funciona como un dict y su `.get(...)` acepta un valor por defecto.

**Ejemplo parecido** con un dict normal en vez de `os.environ`:

```python
precios = {"pan": 1.2, "leche": 0.9}

def precio_de(producto, si_no_hay=None):
    return precios.get(producto, si_no_hay)

precio_de("pan")            # -> 1.2
precio_de("queso")          # -> None
precio_de("queso", 0)       # -> 0
```

### Tarea 4 · `contar_palabras(ruta)`

**Qué pide:** abrir un fichero de texto y devolver **cuántas palabras** tiene (un número entero). Las palabras se separan con `.split()`, que ignora espacios repetidos y saltos de línea.

**Conceptos:** `Path(ruta).read_text(encoding="utf-8")`, `.split()` y `len(...)`.

**Ejemplo parecido:** contar las **líneas** de un fichero (ojo, tú tienes que contar palabras, no líneas):

```python
def contar_lineas(ruta: str) -> int:
    texto = Path(ruta).read_text(encoding="utf-8")   # -> 'hola\nqué tal\n'
    return len(texto.splitlines())                    # -> 2
```

Si te atascas: `python aprender.py pista 5` te da una pista cada vez, de más general a más concreta.
