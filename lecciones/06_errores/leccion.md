# Lección 6 · Errores y excepciones

Todo programa, tarde o temprano, se encuentra con algo que no esperaba: un fichero que no está, un número dividido entre cero, una respuesta de internet que llega rota. En esta lección aprenderás a **leer** los mensajes de error de Python, a **capturarlos** para que tu programa no se caiga, a **lanzar** tus propios errores cuando algo no tiene sentido y a **reintentar** cuando un fallo es pasajero.

## Por qué importa para IA

Un agente de IA vive rodeado de cosas que pueden fallar:

- La API del modelo tarda demasiado o responde «demasiadas peticiones, espera un poco».
- El modelo te devuelve un JSON mal escrito (le falta una llave, usa comillas simples...).
- El modelo llama a una herramienta con argumentos absurdos: una temperatura de 50, un fichero que no existe.

Si tu programa se cae ante el primer fallo, el agente es inútil. Un agente robusto **captura el error, lo convierte en un mensaje y se lo cuenta al modelo** («la herramienta falló porque el fichero no existe»), para que el modelo pruebe otra cosa. Y si el fallo es pasajero (la red), **lo vuelve a intentar**. Eso es exactamente lo que vas a programar.

## Vocabulario de la lección

| Palabra | Qué significa |
|---|---|
| error / excepción | Un aviso de que algo ha salido mal mientras se ejecutaba el programa. En Python se llaman *excepciones* (*exceptions*). Si nadie la atiende, el programa se detiene. |
| lanzar (*raise*) | Provocar una excepción a propósito: «esto está mal, me paro aquí». |
| capturar (*catch*) | Atrapar una excepción con `try`/`except` para decidir tú qué hacer, en vez de dejar que el programa se caiga. |
| traceback | El informe que Python imprime cuando una excepción no se captura: dónde ocurrió y qué tipo de error fue. |
| tipo de excepción | La «categoría» del error: `ValueError`, `KeyError`, `ZeroDivisionError`... Cada uno es una clase distinta. |
| relanzar | Volver a lanzar una excepción que habías capturado, para que la gestione otro. |
| reintento | Volver a ejecutar algo que falló, por si a la segunda funciona. |

## Leer un error (el traceback)

Cuando algo falla y nadie lo captura, Python imprime algo así:

```
Traceback (most recent call last):
  File "calculadora.py", line 7, in <module>
    print(media([]))
  File "calculadora.py", line 2, in media
    return sum(numeros) / len(numeros)
ZeroDivisionError: division by zero
```

Parece un muro de texto, pero tiene un orden fijo. **Léelo de abajo arriba:**

1. La **última línea** es lo más importante: `ZeroDivisionError` es el **tipo** de error y `division by zero` es el **mensaje** (qué pasó).
2. Justo encima está la línea de código exacta que falló: `return sum(numeros) / len(numeros)`, en la línea 2 del archivo, dentro de la función `media`.
3. Más arriba, el «camino» que siguió el programa hasta llegar allí: la línea 7 llamó a `media([])`.

*Analogía:* el traceback es como las migas de pan de Pulgarcito. Abajo del todo está dónde te perdiste; subiendo, el camino que te llevó allí.

## Tipos de excepciones que verás a menudo

| Tipo | Cuándo aparece | Ejemplo que lo provoca |
|---|---|---|
| `ZeroDivisionError` | Dividir entre cero | `10 / 0` |
| `ValueError` | El **tipo** es correcto pero el **valor** no tiene sentido | `int("hola")` |
| `TypeError` | El tipo de dato no vale para esa operación | `"edad: " + 30` |
| `KeyError` | Pides una clave que no está en un dict | `{"a": 1}["b"]` |
| `IndexError` | Pides una posición que no existe en una lista | `[1, 2][5]` |
| `FileNotFoundError` | El fichero no existe | `Path("no.txt").read_text()` |
| `json.JSONDecodeError` | El texto no es JSON válido | `json.loads("{roto")` |
| `TimeoutError` | Algo tardó demasiado | una API que no contesta |

Los mensajes reales que imprime Python:

```python
10 / 0             # ZeroDivisionError: division by zero
int("hola")        # ValueError: invalid literal for int() with base 10: 'hola'
{"a": 1}["b"]      # KeyError: 'b'
json.loads("{x")   # json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
```

## Capturar errores: `try` / `except`

La estructura básica es:

```python
try:
    # código que PUEDE fallar
except TipoDeError:
    # qué hacer SI falla con ese tipo de error
```

*Analogía:* un trapecista con red. El `try` es el salto; el `except` es la red. Si el salto sale bien, la red no se usa. Si sale mal, la red lo recoge y el espectáculo sigue.

```python
def convertir_a_entero(texto):
    try:
        return int(texto)
    except ValueError:
        return 0

convertir_a_entero("42")     # -> 42   (no hubo error: el except ni se mira)
convertir_a_entero("hola")   # -> 0    (int("hola") falló con ValueError y se ejecutó el except)
```

Fíjate en cómo funciona paso a paso con `"hola"`:

1. Python entra en el `try` e intenta `int("hola")`.
2. Eso lanza un `ValueError`. Python **abandona** el `try` en ese mismo instante: el `return int(texto)` no llega a terminar.
3. Busca un `except` que encaje con `ValueError`. Lo encuentra y ejecuta su bloque: `return 0`.

Si el error fuera de otro tipo (por ejemplo un `TypeError` porque le pasaste una lista), ese `except ValueError` **no** lo atraparía y el programa se caería igualmente. Eso es bueno: solo capturas lo que sabes manejar.

### Captura tipos concretos

```python
try:
    precio = precios[producto]
except KeyError:
    precio = None
```

Captura el tipo **concreto** que esperas (`KeyError`, `ValueError`, `ZeroDivisionError`...). Así, si aparece un error distinto que no esperabas (un fallo tuyo de programación), lo verás en vez de esconderlo.

### Capturar «casi todo» y quedarte con el mensaje: `except Exception as e`

A veces no sabes qué puede fallar (por ejemplo, cuando ejecutas una herramienta que no escribiste tú). Entonces usas `Exception`, que es la «categoría madre» de casi todos los errores:

```python
try:
    resultado = 1 / 0
except Exception as e:
    print(type(e).__name__)   # -> ZeroDivisionError   (qué tipo de error fue)
    print(str(e))             # -> division by zero    (el mensaje como texto)
```

- `as e` guarda el error en una variable llamada `e` (puedes llamarla como quieras) para poder mirarlo.
- `str(e)` convierte el error en su mensaje de texto. Esto es clave para contárselo a un modelo de IA, porque el modelo solo entiende texto.

**Evita** el `except:` a secas (sin poner ningún tipo): captura absolutamente todo, incluso que pulses Ctrl+C para parar el programa, y esconde tus propios fallos.

### Varios `except`, `else` y `finally`

```python
try:
    numero = int(texto)
    inverso = 1 / numero
except ValueError:
    print("Eso no es un número")
except ZeroDivisionError:
    print("El cero no tiene inverso")
else:
    print("Todo bien:", inverso)     # solo si NO hubo ningún error
finally:
    print("Fin del cálculo")         # SIEMPRE, haya error o no
```

| `texto` | Lo que se imprime |
|---|---|
| `"4"` | `Todo bien: 0.25` y `Fin del cálculo` |
| `"hola"` | `Eso no es un número` y `Fin del cálculo` |
| `"0"` | `El cero no tiene inverso` y `Fin del cálculo` |

`finally` se usa para «recoger» pase lo que pase: cerrar una conexión a la base de datos, cerrar un fichero, apagar algo.

Si quieres capturar dos tipos con el mismo `except`, van **entre paréntesis**: `except (ValueError, KeyError):`.

## Lanzar tus propios errores: `raise`

A veces **tú** detectas que algo no tiene sentido y quieres parar con un mensaje claro. Para eso está `raise` («levantar», «lanzar»):

```python
def poner_volumen(nivel):
    if nivel < 0 or nivel > 10:
        raise ValueError("El volumen debe estar entre 0 y 10")
    return nivel

poner_volumen(7)    # -> 7
poner_volumen(15)   # ValueError: El volumen debe estar entre 0 y 10
```

- `ValueError("mensaje")` **crea** el error con su mensaje; `raise` lo **lanza**.
- En cuanto se ejecuta `raise`, la función se detiene (como con `return`, pero en modo «algo fue mal»). El `return nivel` no se ejecuta.
- Quien llamó a la función puede capturarlo con `try/except ValueError`.

*Analogía:* el portero de una discoteca. Si no cumples las condiciones, no entras, y te dice por qué.

### Comparaciones encadenadas

Python permite escribir un rango como en matemáticas:

```python
x = 5
0 <= x <= 10          # -> True    (equivale a: 0 <= x and x <= 10)
not 0 <= x <= 10      # -> False   (not le da la vuelta)
0 <= 12 <= 10         # -> False
```

«Ambos incluidos» quiere decir que los extremos también valen: con `<=`, el 0 y el 10 están dentro.

### Traducir un error en otro

A veces capturas un error técnico y lanzas otro más claro para quien use tu función:

```python
def leer_edad(texto):
    try:
        return int(texto)
    except ValueError:
        raise ValueError("La edad tiene que ser un número entero")

leer_edad("treinta")   # ValueError: La edad tiene que ser un número entero
```

Dentro de un `except` puedes hacer un `raise` nuevo. El error original («invalid literal for int()...») queda sustituido por uno con tu mensaje.

## Las funciones también son valores

Esto es nuevo e importantísimo para los agentes. En Python, una función es un **valor** más, como un número o un texto: se puede guardar en una variable, meter en un dict o **pasar como argumento** a otra función.

```python
def saludar(nombre):
    return "Hola " + nombre

saludar            # -> <function saludar at 0x...>   (SIN paréntesis: la función en sí)
saludar("Ana")     # -> 'Hola Ana'                    (CON paréntesis: la ejecutas)

otra = saludar     # ahora 'otra' es la misma función con otro nombre
otra("Luis")       # -> 'Hola Luis'

def aplicar(funcion, valor):
    return funcion(valor)       # ejecuta la función que te pasaron

aplicar(saludar, "Eva")         # -> 'Hola Eva'
aplicar(len, "Eva")             # -> 3
```

*Analogía:* pasar una función es como darle a alguien una receta en vez de un plato. `aplicar` recibe la receta y es él quien la cocina cuando quiere.

Un agente funciona así: guarda sus herramientas en un dict (`{"sumar": sumar, "buscar": buscar}`) y, cuando el modelo pide una, la saca del dict y la ejecuta.

### Funciones rápidas: `lambda`

`lambda` crea una función pequeña de una sola expresión, sin `def` ni nombre. Las verás en los tests:

```python
doble = lambda x: x * 2        # equivale a: def doble(x): return x * 2
doble(4)                       # -> 8
(lambda a, b: a + b)(1, 2)     # -> 3
```

### Recibir cualquier número de argumentos: `*args`

Si pones un asterisco delante de un parámetro, ese parámetro **recoge todos los argumentos sobrantes** en una tupla (una lista que no se puede modificar):

```python
def mostrar(*args):
    print(args)

mostrar()             # -> ()
mostrar(1)            # -> (1,)
mostrar(1, "a", 3)    # -> (1, 'a', 3)
```

Y al revés: un asterisco delante al **llamar** a una función «desempaqueta» la tupla, es decir, la reparte en argumentos sueltos:

```python
def sumar(a, b):
    return a + b

numeros = (2, 5)
sumar(*numeros)       # -> 7    (es lo mismo que sumar(2, 5))
sumar(numeros)        # TypeError: sumar() missing 1 required positional argument: 'b'
```

*Analogía:* `*args` al definir es una bolsa donde caen todos los paquetes que te den; `*args` al llamar es vaciar la bolsa sobre la mesa, paquete a paquete.

Combinado con lo anterior: una función puede recibir **otra función y sus argumentos**, y llamarla después:

```python
def llamar_y_avisar(funcion, *args):
    print("Voy a llamar a", funcion.__name__)
    return funcion(*args)

llamar_y_avisar(sumar, 2, 5)
# Voy a llamar a sumar
# -> 7
```

## Patrón agente: devolver el error como dato

En un agente no queremos que una herramienta rota tumbe todo el programa. En vez de dejar que el error «explote», lo **convertimos en un diccionario** que dice si fue bien o mal:

```python
{"ok": True,  "resultado": 3}                     # cuando todo fue bien
{"ok": False, "error": "division by zero"}        # cuando falló
```

Ese dict se puede pasar a JSON y mandárselo al modelo, que leerá el error y decidirá qué hacer. Es el patrón que usarás en el bucle de agente de la lección 13.

## Reintentos

Algunos fallos son pasajeros: la red se corta un segundo, la API dice «estoy saturada». Lo sensato es **volver a intentarlo** unas cuantas veces antes de rendirse.

*Analogía:* llamas por teléfono y comunica. Vuelves a llamar. A la tercera, si sigue comunicando, te rindes y avisas: «no he podido».

La receta general combina tres cosas que ya conoces: un bucle `for` que da N vueltas, un `try/except` dentro, y un `return` que sale del bucle (y de la función) en cuanto algo funciona:

```python
for intento in range(3):
    try:
        # intentar algo; si funciona, return y se acabó
    except Exception as e:
        # falló: apuntarlo y dejar que el bucle dé otra vuelta
# si llegamos aquí, es que las 3 vueltas fallaron
```

Para «relanzar la última excepción» al final necesitas **haberla guardado** en una variable durante el bucle, porque la `e` del `except` solo es fiable dentro de su bloque (Python la borra al salir de él). Luego basta con `raise variable_guardada`.

```python
ultimo = None
for letra in ["a", "b", "c"]:
    ultimo = letra         # en cada vuelta guardo el último visto
print(ultimo)              # -> c
```

## Errores típicos

| Mensaje de Python | Qué significa y cómo arreglarlo |
|---|---|
| `SyntaxError: multiple exception types must be parenthesized` | Escribiste `except ValueError, KeyError:`. Para varios tipos usa paréntesis: `except (ValueError, KeyError):`. |
| `TypeError: <lambda>() missing 1 required positional argument: 'b'` | Llamaste a la función con la tupla entera (`funcion(args)`) en vez de repartirla (`funcion(*args)`). |
| `TypeError: exceptions must derive from BaseException` | Hiciste `raise` de algo que no es un error, por ejemplo `raise None` (una variable que nunca llegó a guardar un error). |
| `NameError: name 'e' is not defined` | Usaste la `e` del `except` fuera de su bloque. Guárdala en otra variable dentro del `except`. |
| `ZeroDivisionError: division by zero` | Dividiste entre cero y no lo capturaste. |
| `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)` | Intentaste leer como JSON un texto vacío o que no es JSON. |

Otros despistes frecuentes:

- Escribir `return ValueError("...")` en vez de `raise ValueError("...")`. Con `return` no lanzas nada: devuelves el error como si fuera un valor normal y nadie se entera.
- Olvidar el `return` dentro del `try`: la operación se hace, pero la función devuelve `None`.
- Poner el `raise` final **dentro** del bucle de reintentos: entonces se rinde a la primera.
- Usar `except:` o `except Exception:` para todo y no enterarte nunca de tus propios fallos.
- Capturar el tipo equivocado: `except ValueError` no atrapa un `ZeroDivisionError`.

## Tu ejercicio, paso a paso

Abre `ejercicio.py`. Tiene cinco funciones con `...` dentro. Sustituye cada `...` por tu código y comprueba con:

`python aprender.py comprobar 6`

### Tarea 1 · `dividir(a, b)`

**Qué pide:** devolver `a / b`; pero si `b` es 0, en vez de que el programa se caiga, devolver `None`.

**Concepto:** `try/except` capturando el tipo concreto `ZeroDivisionError`. No hace falta ningún `if`: deja que la división falle y captúrala.

**Ejemplo parecido:** sacar un elemento de una lista sin que falle si la posición no existe:

```python
def elemento_seguro(lista, posicion):
    try:
        return lista[posicion]
    except IndexError:
        return None

elemento_seguro([10, 20], 1)   # -> 20
elemento_seguro([10, 20], 9)   # -> None
```

### Tarea 2 · `parsear_json(texto)`

**Qué pide:** convertir un texto JSON en dict con `json.loads`. Si el texto no es JSON válido, `json.loads` lanza `json.JSONDecodeError`; tú debes capturarlo y lanzar en su lugar un `ValueError("JSON inválido")`. La comprobación mira que el mensaje contenga la palabra `JSON`.

**Concepto:** traducir un error en otro (un `raise` dentro del `except`).

**Ejemplo parecido:** convertir texto en número con un error propio y claro:

```python
def leer_precio(texto):
    try:
        return float(texto)
    except ValueError:
        raise ValueError("Precio inválido")

leer_precio("3.5")      # -> 3.5
leer_precio("caro")     # ValueError: Precio inválido
```

### Tarea 3 · `validar_temperatura(t)`

**Qué pide:** si `t` está entre 0 y 2 (los dos incluidos), devolver `t` tal cual. Si no, lanzar un `ValueError` cuyo mensaje contenga la palabra `temperatura`. En los modelos de IA la «temperatura» controla lo creativo que es el modelo, y suele estar entre 0 y 2.

**Conceptos:** comparación encadenada (`0 <= t <= 2`), `not` y `raise`.

**Ejemplo parecido** con otro rango:

```python
def validar_nota(n):
    if not 0 <= n <= 10:
        raise ValueError(f"nota fuera de rango: {n}")
    return n

validar_nota(10)   # -> 10
validar_nota(11)   # ValueError: nota fuera de rango: 11
```

### Tarea 4 · `ejecutar_seguro(funcion, *args)`

**Qué pide:** llamar a `funcion` pasándole los argumentos de `*args`. Si todo va bien, devolver `{"ok": True, "resultado": <lo que devolvió>}`. Si salta **cualquier** error, devolver `{"ok": False, "error": <el mensaje del error como texto>}`.

**Conceptos:** funciones como valores, desempaquetar con `*args`, `except Exception as e` y `str(e)`.

**Ejemplo parecido:** una función que ejecuta otra y devuelve una tupla `(funcionó, valor)`:

```python
def probar(funcion, *args):
    try:
        return (True, funcion(*args))
    except Exception as e:
        return (False, type(e).__name__)

probar(max, 3, 8)        # -> (True, 8)
probar(int, "hola")      # -> (False, 'ValueError')
```

Tú tienes que devolver un **dict** con las claves exactas `"ok"`, `"resultado"` y `"error"`, y en el error el **mensaje** (`str(e)`), no el tipo.

### Tarea 5 · `reintentar(funcion, intentos=3)`

**Qué pide:** llamar a `funcion()` (sin argumentos) hasta `intentos` veces. En cuanto una llamada funcione, devolver su resultado (y no volver a llamar). Si **todas** fallan, relanzar el **último** error que se produjo.

**Conceptos:** `for` con `range(...)`, `try/except` dentro del bucle, `return` para salir en cuanto funcione, guardar el error en una variable y `raise` al final, **fuera** del bucle.

**Ejemplo parecido** (distinto): buscar el primer número de una lista que se pueda convertir a entero; si ninguno se puede, avisar con el último error:

```python
def primer_entero(textos):
    ultimo_error = None
    for t in textos:
        try:
            return int(t)              # si funciona, salimos ya
        except ValueError as e:
            ultimo_error = e           # lo apuntamos y seguimos
    raise ultimo_error                 # ninguno funcionó

primer_entero(["a", "b", "7", "9"])    # -> 7
primer_entero(["a", "b"])              # ValueError: invalid literal for int() with base 10: 'b'
```

En tu caso no recorres una lista de textos: repites la **misma** llamada `funcion()` tantas veces como diga `intentos`.

Si te atascas: `python aprender.py pista 6`.
