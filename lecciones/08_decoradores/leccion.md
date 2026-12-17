# Lección 8 · Decoradores

En la lección anterior pusiste `@dataclass` encima de una clase y, como por arte de magia, la clase ganó un `__init__`. En esta lección vas a descubrir que no hay magia: esa línea con `@` es un **decorador**, y un decorador no es más que **una función que recibe otra función** (o clase) y hace algo con ella. Vas a escribir tus propios decoradores, que es exactamente lo que hace por dentro la librería MCP.

## Por qué importa para IA

Así se declara una herramienta en un servidor MCP (lo harás en la lección 14):

```python
@mcp.tool()
def sumar(a: int, b: int) -> int:
    """Suma dos números."""
    return a + b
```

Esa línea `@mcp.tool()` es un decorador. Sin entenderlo, MCP parece magia negra. Cuando lo entiendas, verás que solo significa: «apunta esta función en la lista de herramientas que el modelo puede usar». Los decoradores también se usan para medir cuánto tarda una llamada al modelo, reintentar automáticamente si falla, guardar respuestas para no pagar dos veces la misma pregunta (cachear) o comprobar permisos.

## Vocabulario de la lección

| Palabra | Qué significa |
|---|---|
| decorador | Una función que recibe una función y devuelve una función (la misma u otra que la envuelve). Se aplica con `@nombre` encima de un `def`. |
| decorar | Aplicar un decorador a una función. |
| registro | Un sitio (normalmente un dict) donde se van apuntando cosas para encontrarlas luego por su nombre. |
| función anidada | Una función definida **dentro** de otra función. |
| envoltorio (*wrapper*) | Una función nueva que «envuelve» a la original: hace algo antes y/o después y, en medio, llama a la original. |
| `__name__` | Atributo que tiene toda función con su nombre como texto. |
| docstring | El texto entre triples comillas justo debajo del `def` que explica qué hace la función. Se guarda en el atributo `__doc__`. |
| `*args` / `**kwargs` | Parámetros que recogen cualquier cantidad de argumentos: por posición (`args`, en una tupla) y por nombre (`kwargs`, en un dict). |

## Paso 1: las funciones son objetos (repaso)

En la lección 6 viste que una función es un valor más. Sin paréntesis hablas de la función; con paréntesis la ejecutas. Y toda función sabe cómo se llama:

```python
def saludar(nombre):
    """Saluda a alguien."""
    return f"Hola {nombre}"

saludar.__name__        # -> 'saludar'
saludar.__doc__         # -> 'Saluda a alguien.'

acciones = {}
acciones["saludo"] = saludar        # la guardo en un dict (sin paréntesis)
acciones["saludo"]("Ana")           # -> 'Hola Ana'   (la saco y la llamo)
```

Además, a una función le puedes **pegar atributos** tuyos, como a un objeto, con un punto:

```python
saludar.veces = 0
saludar.veces = saludar.veces + 1
saludar.veces           # -> 1
```

## Paso 2: una función que recibe una función y la devuelve

```python
FAVORITAS = {}

def marcar_favorita(funcion):
    FAVORITAS[funcion.__name__] = funcion     # la apunto en el registro con su nombre
    return funcion                             # y la devuelvo tal cual, intacta

def despedir(nombre):
    return f"Adiós {nombre}"

despedir = marcar_favorita(despedir)

FAVORITAS              # -> {'despedir': <function despedir at 0x...>}
despedir("Luis")       # -> 'Adiós Luis'   (sigue funcionando igual)
```

Lo que pasa en la línea `despedir = marcar_favorita(despedir)`:

1. Se llama a `marcar_favorita` pasándole la función `despedir` (sin paréntesis: la función, no su resultado).
2. Dentro, se apunta en `FAVORITAS` con la clave `"despedir"`.
3. Se devuelve la misma función, y se vuelve a guardar en la variable `despedir`. Nada ha cambiado para quien la use.

### La arroba `@` es solo un atajo

Escribir `despedir = marcar_favorita(despedir)` después de cada función es pesado. Python ofrece un atajo: poner `@marcar_favorita` justo **encima** del `def`. Estas dos formas son **exactamente** equivalentes:

```python
# Forma larga
def despedir(nombre):
    return f"Adiós {nombre}"
despedir = marcar_favorita(despedir)

# Forma con decorador
@marcar_favorita
def despedir(nombre):
    return f"Adiós {nombre}"
```

*Analogía:* el decorador es como el sello de entrada de un museo. Pasas por la taquilla (el decorador), te apuntan en el libro de visitas (el registro) y sales siendo la misma persona, solo que ahora constas en la lista.

**Muy importante:** lo que devuelve el decorador es lo que queda guardado con el nombre de la función. Si el decorador no tiene `return`, devuelve `None`, y tu función «desaparece»: `despedir` pasaría a valer `None`.

El decorador se ejecuta **una sola vez**, en el momento en que Python lee el `def` (al definir la función), no cada vez que la llamas.

## Paso 3: decorador con parámetros (`@mcp.tool()` lleva paréntesis)

¿Y si quieres elegir con qué nombre se apunta la función? Necesitas pasarle un dato al decorador: `@marcar_como("adios")`. Fíjate en los paréntesis: primero **se llama** a `marcar_como("adios")`, y **lo que eso devuelve** es lo que actúa como decorador. Por tanto, `marcar_como` tiene que ser **una función que devuelve un decorador**.

Antes de verlo, un ejemplo sencillo de «función que crea y devuelve otra función» (se llama *fábrica de funciones*):

```python
def crear_multiplicador(factor):
    def multiplicar(x):           # función anidada: definida dentro de otra
        return x * factor         # puede usar 'factor', que viene de fuera
    return multiplicar            # devuelvo la función, sin llamarla

por_tres = crear_multiplicador(3)
por_tres(10)                      # -> 30
crear_multiplicador(2)(5)         # -> 10   (crear y usar a la vez)
```

La función de dentro «recuerda» las variables de la de fuera (`factor`) aunque la de fuera ya haya terminado. A eso se le llama *closure* (cierre).

Ahora el decorador con parámetro tiene la misma forma, con dos niveles:

```python
COLORES = {}

def pintar(color):                 # nivel 1: recibe el PARÁMETRO
    def decorador(funcion):        # nivel 2: recibe la FUNCIÓN
        COLORES[funcion.__name__] = color
        return funcion
    return decorador               # nivel 1 devuelve el decorador

@pintar("rojo")
def alarma():
    return "¡Fuego!"

COLORES          # -> {'alarma': 'rojo'}
alarma()         # -> '¡Fuego!'
```

`@pintar("rojo")` encima de `def alarma` equivale a:

```python
decorador_rojo = pintar("rojo")     # 1.º: crea un decorador que "sabe" que el color es rojo
alarma = decorador_rojo(alarma)     # 2.º: lo aplica a la función
```

*Analogía:* `pintar("rojo")` es ir a la tienda y pedir «un sello que ponga ROJO». Te dan el sello (el decorador). Luego estampas el sello en la función.

## Paso 4: decorador que envuelve (wrapper)

Los decoradores anteriores devolvían la **misma** función. Pero un decorador también puede devolver una función **nueva** que envuelve a la original, para hacer algo antes o después de cada llamada.

Primero, cómo aceptar «cualquier argumento». Ya conoces `*args` (lección 6), que recoge los argumentos por posición en una tupla. Su hermano `**kwargs` (dos asteriscos; *kwargs* = *keyword arguments*, argumentos con nombre) recoge los argumentos con nombre en un dict:

```python
def mirar(*args, **kwargs):
    print(args, kwargs)

mirar(1, 2)                  # -> (1, 2) {}
mirar(1, extra=5)            # -> (1,) {'extra': 5}
mirar()                      # -> () {}
```

Y con asteriscos al llamar, se reparten de nuevo: `funcion(*args, **kwargs)` pasa a `funcion` exactamente los mismos argumentos que se recibieron. Es la forma de decir «acepta lo que sea y pásalo tal cual».

Ahora, un decorador que avisa cada vez que se llama a una función:

```python
import functools

def avisar(funcion):
    @functools.wraps(funcion)
    def envoltorio(*args, **kwargs):
        print("Llamando a", funcion.__name__)
        resultado = funcion(*args, **kwargs)    # ejecuta la ORIGINAL con los mismos argumentos
        print("Terminado")
        return resultado                         # y devuelve lo que ella devolvió
    return envoltorio                            # devuelvo el envoltorio, no la original

@avisar
def restar(a, b):
    """Resta b de a."""
    return a - b

restar(10, b=4)
# Llamando a restar
# Terminado
# -> 6
```

Desde ahora, `restar` es en realidad `envoltorio`. Cada vez que llamas a `restar(...)`, se ejecuta `envoltorio(...)`, que imprime, llama a la `restar` original y devuelve su resultado.

*Analogía:* el envoltorio es el papel de regalo. Por fuera parece otra cosa, pero dentro sigue estando el regalo de siempre. Y si el papel no «entrega» el regalo (el `return resultado`), quien lo abra se encuentra la caja vacía (`None`).

### `functools.wraps`: que el envoltorio no pierda el nombre

Sin la línea `@functools.wraps(funcion)`, la función decorada «olvidaría» quién era:

```python
restar.__name__     # sin wraps -> 'envoltorio'    con wraps -> 'restar'
restar.__doc__      # sin wraps -> None            con wraps -> 'Resta b de a.'
```

¿Por qué importa en IA? Porque MCP usa el **nombre** y el **docstring** de tus funciones para explicarle al modelo qué herramientas hay y para qué sirven. Si se pierden, el modelo ve una herramienta llamada «envoltorio» sin descripción. `functools.wraps` copia el nombre, el docstring y otros datos de la original al envoltorio. Es, a su vez, un decorador (con parámetro), y se pone encima del `def envoltorio`.

### Envoltorio con memoria: un atributo en la función

Un envoltorio puede guardar datos entre llamadas usando un atributo pegado a sí mismo (lo viste en el Paso 1). Por ejemplo, un decorador que recuerda el **último resultado**:

```python
def recordar_ultimo(funcion):
    @functools.wraps(funcion)
    def envoltorio(*args, **kwargs):
        resultado = funcion(*args, **kwargs)
        envoltorio.ultimo = resultado      # lo guardo en un atributo del envoltorio
        return resultado
    envoltorio.ultimo = None               # valor inicial, ANTES de cualquier llamada
    return envoltorio

@recordar_ultimo
def cuadrado(x):
    return x * x

cuadrado.ultimo     # -> None
cuadrado(3)         # -> 9
cuadrado.ultimo     # -> 9
cuadrado(5)         # -> 25
cuadrado.ultimo     # -> 25
```

Fíjate en dos detalles:

- Dentro de `envoltorio` se usa `envoltorio.ultimo` (el atributo), no una variable suelta `ultimo`. Una variable suelta no se puede modificar así desde la función de dentro (daría `UnboundLocalError`).
- El valor inicial se pone **fuera** del `def envoltorio`, después de definirlo y antes del `return envoltorio`. Así existe desde el principio, incluso si nadie ha llamado todavía a la función.

## Resumen de las tres formas

| Forma | Cómo se usa | Qué devuelve el decorador |
|---|---|---|
| Registrar | `@registrar` | la **misma** función, tras apuntarla |
| Con parámetros | `@herramienta("nombre")` | una función que devuelve un decorador (dos niveles) |
| Envolver | `@contar_llamadas` | una función **nueva** (el envoltorio) que llama a la original |

Usos reales: `@mcp.tool()` (registrar con parámetros), `@functools.cache` (guardar resultados), `@dataclass` (modifica una clase), decoradores de reintento como los de la librería `tenacity`.

## Errores típicos

| Mensaje de Python | Qué significa y cómo arreglarlo |
|---|---|
| `TypeError: 'NoneType' object is not callable` | Tu decorador no tiene `return`, así que la función decorada pasó a valer `None` y al llamarla falla. Añade `return funcion` (o `return envoltorio`). |
| `TypeError: registrar() missing 1 required positional argument: 'funcion'` | Pusiste paréntesis a un decorador que no los lleva: `@registrar()`. Sin parámetros, va sin paréntesis: `@registrar`. |
| `TypeError: herramienta.<locals>.decorador() takes 1 positional argument but 2 were given` | Al revés: usaste `@herramienta` sin paréntesis en un decorador que necesita parámetro. Debe ser `@herramienta("nombre")`. |
| `AttributeError: 'function' object has no attribute 'llamadas'` | Usas `envoltorio.llamadas` antes de haberle dado un valor inicial. Pon `envoltorio.llamadas = 0` fuera del `def envoltorio`, antes del `return`. |
| `UnboundLocalError: cannot access local variable 'llamadas' where it is not associated with a value` | Intentas hacer `llamadas += 1` con una variable suelta de la función de fuera. Usa un atributo: `envoltorio.llamadas += 1`. |
| La función decorada devuelve `None` | El envoltorio llama a la original pero no hace `return` de su resultado. |
| `__name__` sale como `'envoltorio'` | Falta `@functools.wraps(funcion)` encima de `def envoltorio`. |

Otros despistes frecuentes:

- Escribir `return funcion()` (con paréntesis) en un decorador de registro: ejecutas la función al decorarla en vez de devolverla.
- En el decorador con parámetros, devolver `decorador()` (llamándolo) en vez de `decorador`.
- Olvidar pasar `*args, **kwargs` a la original: `funcion()` a secas falla si la función necesitaba argumentos.
- Usar el parámetro equivocado como clave: en `herramienta` la clave es el `nombre` que te pasan, no `funcion.__name__`.

## Tu ejercicio, paso a paso

Abre `ejercicio.py`. Hay un dict global `HERRAMIENTAS` (vacío) que funciona como registro, y tres decoradores por escribir. Comprueba con:

`python aprender.py comprobar 8`

### Tarea 1 · `registrar(funcion)`

**Qué pide:** un decorador sin parámetros. Debe apuntar la función en `HERRAMIENTAS`, usando como clave su nombre (`funcion.__name__`), y devolverla sin cambios. Después de esto:

```python
@registrar
def sumar(a, b):
    return a + b

HERRAMIENTAS      # -> {'sumar': <function sumar ...>}
sumar(1, 2)       # -> 3
```

**Conceptos:** decorador de registro (Paso 2) y `__name__`.

**Ejemplo parecido:** `marcar_favorita` del Paso 2. Tu función hace lo mismo pero con el dict `HERRAMIENTAS`. Otro ejemplo distinto, que apunta solo los nombres en una lista:

```python
NOMBRES = []

def apuntar_nombre(funcion):
    NOMBRES.append(funcion.__name__)
    return funcion
```

### Tarea 2 · `herramienta(nombre)`

**Qué pide:** un decorador **con parámetro**, como `@mcp.tool()`. Al escribir `@herramienta("suma_numeros")` encima de una función, esta debe quedar guardada en `HERRAMIENTAS["suma_numeros"]` (la clave es el texto que se le pasa, **no** el nombre de la función) y seguir funcionando igual.

```python
@herramienta("suma_numeros")
def sumar(a, b):
    return a + b

list(HERRAMIENTAS)   # -> ['suma_numeros']
sumar(2, 3)          # -> 5
```

**Conceptos:** función que devuelve un decorador (Paso 3): dos niveles de `def`, y dos `return`.

**Ejemplo parecido:** `pintar(color)` del Paso 3. Allí se guarda el color usando el nombre de la función como clave; tú tienes que guardar la **función** usando el **parámetro** como clave.

### Tarea 3 · `contar_llamadas(funcion)`

**Qué pide:** un decorador que envuelve. La función decorada debe tener un atributo `.llamadas` que empieza en `0` y sube en 1 cada vez que se la llama. Debe seguir aceptando cualquier argumento (posición y nombre), devolver el mismo resultado que la original y conservar su nombre y docstring.

```python
@contar_llamadas
def doble(x, extra=0):
    """Dobla."""
    return x * 2 + extra

doble.llamadas      # -> 0
doble(2)            # -> 4
doble(3, extra=1)   # -> 7
doble.llamadas      # -> 2
doble.__name__      # -> 'doble'
```

**Conceptos:** envoltorio con `*args, **kwargs`, `@functools.wraps(funcion)` y atributo en la función (Paso 4).

**Ejemplo parecido:** `recordar_ultimo` del Paso 4. La estructura es la misma; la diferencia es **qué** guardas en el atributo y **cómo** cambia: allí se guarda el último resultado, aquí tienes que llevar la cuenta de las llamadas (empieza en 0 y súmale 1 en cada llamada, antes o después de llamar a la original).

Si te atascas: `python aprender.py pista 8`.
