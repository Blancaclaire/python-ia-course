# Lección 13 · El bucle de un agente

## Qué vas a aprender
En esta lección juntas casi todo lo anterior para construir el corazón de cualquier herramienta de IA "inteligente": el **bucle de un agente**. Al terminar sabrás:

- Qué es un **agente** y en qué se diferencia de un chatbot normal.
- Cómo funciona el ciclo **pensar → llamar a una herramienta → observar → repetir**.
- Cómo crece la **lista de mensajes** (el historial) en cada vuelta del bucle.
- Por qué un agente necesita un **límite de pasos** y cómo hacer que los errores no lo rompan.

Y lo mejor: verás que todo esto son cosas que ya conoces (`for`, `if`, diccionarios, listas, `try/except` y `raise`). No hay magia.

---

## Primero, el vocabulario
Antes de empezar, aquí tienes las palabras que vamos a usar. Vuelve aquí si alguna se te olvida.

| Palabra | Qué significa |
|---------|---------------|
| **Modelo** (o LLM) | El programa de IA que lee texto y escribe texto (GPT, Claude, Llama...). Lo usaste en la lección 11. |
| **Herramienta** (tool) | Una función normal de Python que el modelo puede *pedir* que ejecutemos, por ejemplo `sumar(a, b)` o `buscar_cliente(nombre)`. La viste en la lección 12. |
| **Agente** | Un programa que deja al modelo usar herramientas **varias veces seguidas** hasta resolver una tarea. |
| **Mensajes** (historial) | La lista con toda la conversación hasta ahora. El modelo no tiene memoria: en cada llamada le enviamos la lista entera. |
| **Rol** (`role`) | Quién dijo cada mensaje: `"user"` (la persona), `"assistant"` (el modelo) o `"tool"` (el resultado de una herramienta). |
| **Paso** | Una vuelta del bucle: una llamada al modelo (y, si la pide, una herramienta). |

---

## Qué es un agente (y qué no es)
Un **chatbot normal** funciona así: tú preguntas, el modelo responde, fin. Una sola llamada.

Pero un modelo, por sí solo, **no puede hacer cosas**: no puede consultar tu base de datos, no sabe la hora actual, no puede leer un fichero de tu ordenador y a veces se equivoca haciendo cuentas. Lo único que sabe hacer es escribir texto.

La idea del agente es muy sencilla: le decimos al modelo "estas son las herramientas que tienes" (lección 12) y, cuando el modelo responde, puede hacer dos cosas:

1. Responder con el **texto final** para el usuario ("La suma es 5").
2. **Pedirnos** que ejecutemos una herramienta ("por favor, ejecuta `sumar` con `a=2` y `b=3`").

Fíjate bien: **el modelo nunca ejecuta nada**. Solo *pide*. Quien ejecuta la función es **tu código Python**. Luego tu código le devuelve el resultado al modelo, y el modelo vuelve a decidir: ¿ya puedo responder o necesito otra herramienta?

Una analogía: imagina a un jefe (el modelo) que no puede levantarse de la silla, y a un becario (tu código) que hace los recados. El jefe dice "tráeme el informe de ventas". El becario lo trae. El jefe lo lee y dice "ahora calcula el total". El becario calcula. El jefe ya tiene lo que necesita y da la respuesta. **Un agente es ese ir y venir, escrito con un bucle.**

---

## El bucle: pensar → actuar → observar → repetir
Todos los agentes del mundo (los de OpenAI, los de LangGraph, Copilot...) siguen este ciclo:

1. **Pensar**: le enviamos los mensajes al modelo y él decide qué hacer.
2. **Actuar**: si pidió una herramienta, nuestro código la ejecuta.
3. **Observar**: añadimos el resultado a los mensajes, para que el modelo lo "vea".
4. **Repetir**: volvemos al punto 1, hasta que el modelo dé una respuesta de texto.

```
usuario ──► [mensajes] ──► MODELO ──┬─► texto final  ──► FIN (return)
                ▲                   │
                │                   └─► "llama a la herramienta X(args)"
                │                              │
                │                       tu código ejecuta X
                │                              │
                └──── resultado de X ◄─────────┘ (se añade a los mensajes)
```

En Python, "repetir hasta que pase algo" es un bucle `for` (lección 3) con un `return` dentro que sale de la función cuando ya tenemos la respuesta final.

---

## El "modelo" de este ejercicio: un modelo falso
Llamar a un modelo real cuesta dinero, necesita internet y una clave de API, y además responde cosas distintas cada vez (lo que hace muy difícil comprobar si tu código está bien). Por eso, en el ejercicio tu función recibirá un **modelo falso**.

Un **modelo falso** (en inglés *mock*) es una función que *se hace pasar* por el modelo real, pero que responde siempre lo mismo, de forma predecible. Recibe la lista de mensajes y devuelve un diccionario con una de estas dos formas:

```python
# Forma 1: respuesta final (texto para el usuario)
{"tipo": "texto", "contenido": "La suma es 5"}

# Forma 2: el modelo quiere usar una herramienta
{"tipo": "herramienta", "nombre": "sumar", "argumentos": {"a": 2, "b": 3}}
```

Para saber cuál de las dos te ha llegado, miras la clave `"tipo"`:

```python
respuesta = {"tipo": "herramienta", "nombre": "sumar", "argumentos": {"a": 2, "b": 3}}
respuesta["tipo"]          # -> 'herramienta'
respuesta["nombre"]        # -> 'sumar'
respuesta["argumentos"]    # -> {'a': 2, 'b': 3}
```

Ojo: un diccionario de tipo `"herramienta"` **no tiene** la clave `"contenido"`, y uno de tipo `"texto"` **no tiene** `"nombre"`. Si intentas leer una clave que no existe, Python lanza `KeyError` (lección 6).

Un modelo falso muy sencillo podría ser este. Fíjate en que "decide" mirando el **último** mensaje de la lista (`mensajes[-1]`, lección 2):

```python
def modelo_falso(mensajes):
    ultimo = mensajes[-1]
    if ultimo["role"] == "tool":            # ya le hemos dado un resultado
        return {"tipo": "texto", "contenido": f"El resultado es {ultimo['content']}"}
    return {"tipo": "herramienta", "nombre": "sumar", "argumentos": {"a": 2, "b": 3}}

modelo_falso([{"role": "user", "content": "¿2+3?"}])
# -> {'tipo': 'herramienta', 'nombre': 'sumar', 'argumentos': {'a': 2, 'b': 3}}
```

En la vida real sustituirías esa función por una llamada a la API (lección 11) y convertirías su respuesta a este mismo formato. **El bucle sería idéntico.** Esa es la gracia: si tu bucle funciona con el modelo falso, funcionará con el real.

---

## Las herramientas: un diccionario de funciones
En Python una función es un valor más, como un número o un texto: se puede guardar en una variable o en un diccionario **sin ejecutarla** (fíjate: sin paréntesis). Así que guardamos las herramientas en un diccionario `{nombre: función}`:

```python
def restar(a, b):
    return a - b

herramientas = {"restar": restar, "doble": lambda x: x * 2}

herramientas["restar"]          # -> <function restar ...>   (la función, sin ejecutar)
herramientas["restar"](10, 4)   # -> 6                        (ahora sí, con paréntesis)
herramientas["doble"](21)       # -> 42
```

Una `lambda` (que verás en los tests) es solo una forma corta de escribir una función de una línea: `lambda a, b: a + b` equivale a una función que recibe `a` y `b` y devuelve `a + b`.

### Llamar con `**argumentos`
El modelo nos da los argumentos dentro de un diccionario, por ejemplo `{"a": 10, "b": 4}`. Para pasárselos a la función usamos `**` (lo viste en la lección 4): **desempaqueta** el diccionario y convierte cada pareja clave-valor en un argumento con nombre.

```python
args = {"a": 10, "b": 4}
restar(**args)        # es exactamente lo mismo que restar(a=10, b=4)
# -> 6

nombre = "restar"
herramientas[nombre](**args)   # buscamos la función por su nombre y la llamamos
# -> 6
```

Esta línea, "buscar por nombre y llamar con `**`", es el **Actuar** del agente.

---

## Los mensajes: cómo crece el historial
El modelo **no recuerda nada** entre llamadas. Cada vez que lo llamamos tenemos que darle la conversación completa. Por eso vamos guardando todo en una lista de mensajes, donde cada mensaje es un diccionario con, al menos, `role` y `content`.

Al empezar, la lista solo tiene la pregunta del usuario:

```python
mensajes = [{"role": "user", "content": "¿Cuánto es 2+3?"}]
len(mensajes)   # -> 1
```

Cada vez que el modelo pide una herramienta y la ejecutamos, añadimos **dos** mensajes con `.append()` (lección 2):

```python
# 1) Qué pidió el modelo (para que recuerde que lo pidió)
{"role": "assistant", "content": "[llamada] sumar {'a': 2, 'b': 3}"}

# 2) Qué salió al ejecutar la herramienta
{"role": "tool", "name": "sumar", "content": "5"}
```

Detalles importantes:

- El mensaje `"tool"` lleva también la clave `"name"`, para saber de qué herramienta viene el resultado.
- El `content` **siempre es texto** (`str`). Las herramientas pueden devolver un número, una lista... pero los mensajes que se envían a un modelo son texto. Por eso se convierte con `str(resultado)`: `str(5)` -> `'5'`.
- Si metes un diccionario dentro de un f-string, Python lo escribe tal cual, con sus llaves y comillas. No tienes que formatearlo tú.

```python
nombre = "sumar"
argumentos = {"a": 2, "b": 3}
f"[llamada] {nombre} {argumentos}"   # -> "[llamada] sumar {'a': 2, 'b': 3}"
str(5)                               # -> '5'
```

Así, en cada paso con herramienta la lista crece en 2: empieza con 1 mensaje, después 3, después 5...

---

## Traza completa, paso a paso
Así se ve una ejecución completa del agente con la pregunta "¿2+3?", el modelo falso de arriba y `herramientas = {"sumar": lambda a, b: a + b}`. Léela despacio: es exactamente lo que tiene que hacer tu código.

```
INICIO
  mensajes = [ {user: "¿2+3?"} ]                                   (1 mensaje)

PASO 1  (primera vuelta del for)
  PENSAR    modelo(mensajes)
            -> {"tipo": "herramienta", "nombre": "sumar", "argumentos": {"a": 2, "b": 3}}
            ¿es "texto"? NO  -> hay que ejecutar una herramienta
  ACTUAR    herramientas["sumar"](a=2, b=3)  -> 5
  OBSERVAR  mensajes.append({assistant: "[llamada] sumar {'a': 2, 'b': 3}"})
            mensajes.append({tool, name="sumar": "5"})
            mensajes = [ {user}, {assistant}, {tool} ]                (3 mensajes)

PASO 2  (segunda vuelta del for)
  PENSAR    modelo(mensajes)       (el último mensaje es "tool")
            -> {"tipo": "texto", "contenido": "El resultado es 5"}
            ¿es "texto"? SÍ -> return "El resultado es 5"

FIN   ejecutar_agente(...) devuelve "El resultado es 5"
      (solo se han usado 2 de los 5 pasos permitidos)
```

Si la pregunta no necesita herramientas, el modelo responde con texto en el PASO 1 y el agente termina enseguida, con la lista de mensajes sin crecer.

---

## Regla 1: los errores de las herramientas no rompen el agente
¿Qué pasa si la herramienta falla? Por ejemplo, el modelo pide una herramienta que no existe, o la función lanza una excepción (dividir entre cero, un fichero que no está...). Si no hacemos nada, la excepción "sube" y **todo el programa se detiene**. Mal: el usuario se queda sin respuesta.

Lo que hacen los buenos agentes es **atrapar** el error con `try/except` (lección 6) y **dárselo al modelo como resultado**. Así el modelo lo lee y puede corregirse (probar con otros argumentos, usar otra herramienta o explicar el problema).

```python
def dividir(a, b):
    return a / b

herramientas = {"dividir": dividir}

try:
    resultado = herramientas["dividir"](a=1, b=0)
except Exception as e:
    resultado = f"error: {e}"
resultado   # -> 'error: division by zero'

try:
    resultado = herramientas["volar"](a=1)      # "volar" no está en el diccionario
except Exception as e:
    resultado = f"error: {e}"
resultado   # -> "error: 'volar'"   (un KeyError también es una Exception)
```

`except Exception as e` atrapa casi cualquier error y lo guarda en la variable `e`; `f"error: {e}"` lo convierte en un texto legible. Fíjate en que **una herramienta que no existe** (`KeyError`) y **una herramienta que explota** (`ValueError`, `ZeroDivisionError`...) se tratan igual: con un único `try` que envuelva la búsqueda y la llamada.

---

## Regla 2: un límite de pasos (`max_pasos`)
Un modelo puede "atascarse": pedir la misma herramienta una y otra vez, sin dar nunca la respuesta final. Con un `while True` el programa no terminaría jamás, y con un modelo real **cada vuelta cuesta dinero**. Por eso todo agente tiene un número máximo de pasos.

En Python lo hacemos con `for _ in range(max_pasos):`. Recuerda (lección 3):

- `range(3)` produce 0, 1, 2: el bucle da como mucho 3 vueltas.
- `_` es un nombre de variable normal; por convención significa "este número no lo voy a usar, solo quiero repetir".

¿Y cómo sabemos que se acabaron los pasos? Muy fácil: `return` sale de la función **inmediatamente**, incluso desde dentro de un bucle. Si el código llega a la línea que hay **después** del `for`, es porque nunca se hizo `return`, es decir, el modelo no dio respuesta final a tiempo. Ahí lanzamos un error con `raise` (lección 6):

```python
def buscar_primer_par(numeros, max_intentos=3):
    for i in range(max_intentos):
        if numeros[i] % 2 == 0:
            return numeros[i]          # sale de la función: el raise no se ejecuta
    raise RuntimeError("No encontré ningún par a tiempo")   # solo llega aquí si el for terminó

buscar_primer_par([1, 4, 5])      # -> 4
buscar_primer_par([1, 3, 5])      # -> RuntimeError: No encontré ningún par a tiempo
```

Fíjate en la sangría: el `raise` está alineado con el `for`, no dentro de él. Si lo metes dentro del bucle, se lanzaría en la primera vuelta.

---

## Del modelo falso al modelo real
Cuando quieras usar un modelo de verdad, lo único que cambia es la función `modelo`:

1. Convierte `mensajes` al formato de la API y envía también los esquemas de tus herramientas (lecciones 11 y 12).
2. Si la API responde con una petición de herramienta (en OpenAI se llama `tool_calls`), devuelve `{"tipo": "herramienta", ...}`.
3. Si responde con texto, devuelve `{"tipo": "texto", ...}`.

El bucle no se toca. En las lecciones 14 y 15 verás que las herramientas pueden incluso vivir en otro programa (un servidor MCP), y el bucle seguirá siendo este.

Un consejo más mientras desarrollas: añade `print(...)` dentro del bucle para ver qué pide el modelo en cada paso. Es la forma más rápida de entender qué está pasando (luego puedes quitarlos o usar el módulo `logging`).

---

## Errores típicos
| Lo que ves | Qué significa |
|------------|---------------|
| `KeyError: 'contenido'` | Has leído `respuesta["contenido"]` antes de comprobar el tipo. Las respuestas de tipo `"herramienta"` no tienen esa clave: mira primero `respuesta["tipo"]`. |
| `TypeError: <lambda>() missing 1 required positional argument: 'b'` | Has llamado a la herramienta con `(argumentos)` en vez de `(**argumentos)`: le pasaste el diccionario entero como un solo argumento. |
| `RuntimeError: Se superó el máximo de pasos` en un test que debía funcionar | Probablemente no añades los mensajes a la lista. El modelo falso nunca ve el mensaje `"tool"`, así que pide la herramienta una y otra vez. |
| El test dice `devolvió None` | Te falta un `return` con el contenido, o lo escribiste en el sitio equivocado. Una función sin `return` devuelve `None`. |
| El test dice `mensaje tool: {... 'content': 5}` | El `content` debe ser texto: usa `str(resultado)`, no el número tal cual. |
| `ValueError: boom` (o `KeyError: 'sumar'`) detiene todo | No has envuelto la llamada a la herramienta en `try/except`, o el `try` solo cubre una parte (la búsqueda o la llamada, pero no las dos). |
| `debía lanzar RuntimeError al superar max_pasos` | Falta el `raise RuntimeError(...)` después del `for`, o lo has puesto dentro del bucle, o has escrito otro tipo de error. |
| `IndentationError` | Revisa la sangría: todo el algoritmo va dentro del `for`, y el `raise` va fuera (alineado con el `for`). |

---

## Tu ejercicio, paso a paso
Abre `ejercicio.py`. Tienes que escribir el cuerpo de **una sola función**, `ejecutar_agente(modelo, herramientas, pregunta, max_pasos=5)`, que devuelve el texto final del modelo. Los tests la llaman con modelos falsos distintos. Vamos tarea por tarea. Los ejemplos de abajo son **parecidos pero diferentes**: te enseñan la técnica, no la solución.

### Tarea 1 · Crear la lista de mensajes
**Qué pide:** una variable `mensajes` que sea una lista con un único diccionario: el mensaje del usuario, con `role` igual a `"user"` y `content` igual a la `pregunta`.

**Concepto:** listas y diccionarios (lección 2).

**Ejemplo parecido:** una lista de la compra que empieza con un elemento.

```python
producto = "pan"
lista = [{"articulo": producto, "cantidad": 1}]
lista          # -> [{'articulo': 'pan', 'cantidad': 1}]
```

### Tarea 2 · El bucle con límite
**Qué pide:** repetir como mucho `max_pasos` veces todo lo que viene después (tareas 3 a 6).

**Concepto:** `for _ in range(n)` (lección 3). Todo lo de dentro va con una sangría más.

**Ejemplo parecido:**

```python
for _ in range(3):
    print("intento")
# imprime "intento" 3 veces
```

### Tarea 3 · Preguntar al modelo (PENSAR)
**Qué pide:** dentro del bucle, llamar a `modelo` pasándole la lista de mensajes y guardar lo que devuelva en una variable (por ejemplo `respuesta`).

**Concepto:** las funciones son valores; `modelo` es un parámetro que contiene una función y se llama con paréntesis.

**Ejemplo parecido:**

```python
def ejecutar(operacion, datos):
    resultado = operacion(datos)     # 'operacion' es una función que nos han pasado
    return resultado

ejecutar(len, [1, 2, 3])   # -> 3
ejecutar(max, [1, 7, 3])   # -> 7
```

### Tarea 4 · Si es texto, terminar
**Qué pide:** si el `"tipo"` de la respuesta es `"texto"`, devolver (`return`) el valor de su clave `"contenido"`. Ese `return` sale de la función y termina el agente.

**Concepto:** `if` con `==` (lección 3), acceso a diccionarios y `return` (lección 4).

**Ejemplo parecido:**

```python
pedido = {"estado": "listo", "plato": "paella"}
if pedido["estado"] == "listo":
    print(pedido["plato"])     # -> paella
```

### Tarea 5 · Si es herramienta, ejecutarla sin morir (ACTUAR)
**Qué pide:** si no era texto, leer `"nombre"` y `"argumentos"` de la respuesta, buscar la función en el diccionario `herramientas` y llamarla con `**argumentos`. Todo eso dentro de un `try`; si falla por lo que sea (no existe o lanza una excepción), el resultado tiene que ser el texto `f"error: {e}"`.

**Concepto:** diccionario de funciones, `**` para desempaquetar (lección 4) y `try/except Exception as e` (lección 6).

**Ejemplo parecido** (otro tema, misma técnica: una centralita que ejecuta comandos por nombre):

```python
comandos = {"saludar": lambda persona: f"hola {persona}"}
peticion = {"comando": "despedir", "datos": {"persona": "Ana"}}

try:
    salida = comandos[peticion["comando"]](**peticion["datos"])
except Exception as e:
    salida = f"fallo: {e}"
salida   # -> "fallo: 'despedir'"
```

En tu ejercicio el texto debe empezar por `error: ` (no `fallo: `), y las claves son las del modelo: `"nombre"` y `"argumentos"`.

### Tarea 6 · Guardar lo ocurrido en el historial (OBSERVAR)
**Qué pide:** añadir a `mensajes`, en este orden, dos diccionarios:

1. `{"role": "assistant", "content": f"[llamada] {nombre} {argumentos}"}`
2. `{"role": "tool", "name": nombre, "content": str(resultado)}`

Esto se hace tanto si la herramienta funcionó como si dio error (por eso va **después** del `try/except`, no dentro). Un test comprueba exactamente las claves y el orden de los roles: `user`, `assistant`, `tool`.

**Concepto:** `.append()` (lección 2), f-strings y `str()` (lección 1).

**Ejemplo parecido:**

```python
diario = []
accion, resultado = "regar", 3
diario.append({"quien": "jardinero", "texto": f"[hecho] {accion}"})
diario.append({"quien": "sensor", "valor": str(resultado)})
diario   # -> [{'quien': 'jardinero', 'texto': '[hecho] regar'}, {'quien': 'sensor', 'valor': '3'}]
```

### Tarea 7 · Si se acaban los pasos, avisar
**Qué pide:** después del bucle (fuera del `for`, misma sangría que el `for`), lanzar `RuntimeError("Se superó el máximo de pasos")`.

**Concepto:** `raise` (lección 6) y la idea de que solo se llega ahí si nunca se ejecutó el `return`.

**Ejemplo parecido:** mira la función `buscar_primer_par` de la sección "Regla 2".

### Cómo comprobarlo
Ejecuta `python aprender.py comprobar 13`. Los tests prueban: una pregunta con herramienta, una respuesta directa sin herramientas, que el historial tenga la forma correcta, una herramienta que lanza excepción, una herramienta que no existe y un modelo que nunca termina. Si uno falla, lee su mensaje y búscalo en "Errores típicos". Si te atascas, `python aprender.py pista 13` te da pistas cada vez más concretas.
