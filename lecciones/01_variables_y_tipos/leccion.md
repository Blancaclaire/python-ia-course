# Lección 1 · Variables, tipos y f-strings

## Antes de empezar: qué es programar
Programar es escribir **instrucciones** para que el ordenador las siga al pie de la letra. El ordenador no adivina nada: hace exactamente lo que pone, ni más ni menos. Si una instrucción tiene una falta de ortografía, no "entiende lo que querías decir": se para y te muestra un **error**.
Python es un **lenguaje de programación**: una forma de escribir esas instrucciones que es fácil de leer para las personas y que el ordenador sabe ejecutar. Es el lenguaje más usado en inteligencia artificial, y por eso lo aprendes aquí.

> Analogía: un programa es como una receta de cocina. Se lee de arriba abajo, paso a paso, y cada paso tiene que estar escrito con precisión.

## Por qué importa para IA
Todo lo que harás en este curso (llamar a un modelo como ChatGPT, crear una herramienta para un agente, montar un servidor MCP, leer datos de una base de datos) consiste en lo mismo: **guardar datos con un nombre** y **combinarlos**. Por ejemplo: guardar el nombre del modelo que quieres usar, el texto que le vas a preguntar y cuántas palabras como máximo quieres que responda.
Esos "datos con nombre" se llaman **variables**, y son lo primero que hay que dominar.

## Cómo se ejecuta Python
Un archivo de Python termina en `.py` (por ejemplo `ejercicio.py`). Python lo lee **de arriba abajo, línea a línea**, y ejecuta cada línea en orden. Si la línea 5 usa algo que se crea en la línea 8, fallará, porque cuando llega a la 5 todavía no existe.
Para ejecutar un archivo, en la terminal (la ventana donde se escriben órdenes) escribes:

```
python mi_archivo.py
```

También puedes escribir solo `python` y pulsar Enter. Entrarás en el **intérprete interactivo**: aparece `>>>` y cada línea que escribas se ejecuta al momento y te enseña el resultado. Para salir, escribe `exit()`. Úsalo mucho: es tu laboratorio para probar cosas sin miedo a romper nada.

```python
>>> 2 + 3
5
>>> "hola".upper()
'HOLA'
```

## Valores y tipos
Un **valor** es un dato concreto: el número `1000`, el texto `"gpt-4o"`, el decimal `0.7`... Cada valor tiene un **tipo**, que dice qué clase de dato es y, por tanto, qué se puede hacer con él (los números se pueden sumar; los textos, pasar a mayúsculas).
Los tipos básicos que usarás todo el rato son estos:

| Tipo | Nombre en Python | Ejemplos | Para qué sirve en IA |
|---|---|---|---|
| Texto | `str` (de *string*, cadena) | `"gpt-4o"`, `'Hola'` | prompts, respuestas, nombres de modelo |
| Número entero | `int` (de *integer*) | `1000`, `-3`, `0` | número de tokens, intentos |
| Número decimal | `float` (de *floating point*) | `0.7`, `3.14` | temperatura, precios |
| Verdadero o falso | `bool` (de *boolean*) | `True`, `False` | activar o no una opción |
| Nada | `None` | `None` | "todavía no hay valor" |

Detalles importantes:

- El texto **siempre va entre comillas**, dobles `"..."` o simples `'...'`. Sin comillas, Python cree que es el nombre de una variable.
- Los números **van sin comillas**. `1000` es un número; `"1000"` es un texto que contiene los caracteres 1, 0, 0 y 0.
- Los decimales se escriben con **punto**, no con coma: `0.7`, nunca `0,7`.
- `True`, `False` y `None` van **con la primera letra en mayúscula**. `true` no existe en Python.

Puedes preguntarle a Python el tipo de un valor con `type()`:

```python
type("hola")    # -> <class 'str'>
type(1000)      # -> <class 'int'>
type(0.7)       # -> <class 'float'>
type(True)      # -> <class 'bool'>
type("1000")    # -> <class 'str'>   (¡las comillas lo convierten en texto!)
```

## Variables: ponerle nombre a un valor
Una **variable** es un nombre que apunta a un valor, para poder usarlo después.

> Analogía: una variable es una caja con una etiqueta. La etiqueta es el nombre (`modelo`) y dentro está el valor (`"gpt-4o"`). Cuando escribes el nombre, Python mira qué hay dentro de la caja.

Se crea con el signo `=`, que en Python significa **asignar** ("guarda esto en esta caja"), no "es igual a" como en matemáticas. Se lee de derecha a izquierda: primero se calcula lo de la derecha y luego se guarda en el nombre de la izquierda.

```python
ciudad = "Madrid"        # crea la variable ciudad con el texto "Madrid"
edad = 30                # una variable con un entero
precio = 2.5             # una con un decimal
activo = False           # una con un booleano
print(ciudad)            # -> Madrid
print(edad + 1)          # -> 31
```

`print(...)` es una **función** (una orden con nombre que hace algo; las verás a fondo en la lección 4) que **muestra un valor por pantalla**. Lo que pones entre los paréntesis se llama **argumento**: el dato que le das a la función para que trabaje con él.
Puedes cambiar lo que hay dentro de una variable volviendo a asignar:

```python
edad = 30
edad = edad + 1      # calcula 30 + 1 y lo guarda de nuevo en edad
print(edad)          # -> 31
```

Python **no necesita que le digas el tipo** de una variable: lo deduce del valor que le das.
Reglas para los nombres de variable:

- Solo letras, números y `_`, y no pueden empezar por número: `max_tokens` vale, `1modelo` no.
- Sin espacios. Evita tildes y eñes (se puede, pero no se acostumbra).
- Distingue mayúsculas: `Modelo` y `modelo` son dos variables distintas.
- Convención: todo en minúsculas separando palabras con guion bajo, como `precio_total`. Se llama *snake_case*.

## Operaciones con números
Con los números puedes hacer cuentas. El símbolo que hace la operación se llama **operador**.

```python
2 + 3       # -> 5      suma
10 - 4      # -> 6      resta
3 * 4       # -> 12     multiplicación (con asterisco, no con x)
7 / 2       # -> 3.5    división normal (el resultado siempre es float)
8 / 2       # -> 4.0    ¡también float, aunque sea exacta!
7 // 2      # -> 3      división entera (quita los decimales)
7 % 2       # -> 1      resto de la división (7 = 2*3 + 1)
2 ** 10     # -> 1024   potencia (2 elevado a 10)
```

Se respeta el orden de las matemáticas: primero potencias, luego multiplicaciones y divisiones, y al final sumas y restas; a igualdad, de izquierda a derecha. Los paréntesis cambian el orden:

```python
2 + 3 * 4            # -> 14
(2 + 3) * 4          # -> 20
3000 / 1000 * 0.01   # -> 0.03   (primero 3000/1000 = 3.0, luego 3.0 * 0.01)
```

Las operaciones funcionan igual con variables, porque Python sustituye cada nombre por su valor:

```python
palabras = 300
precio_por_palabra = 0.02
total = palabras * precio_por_palabra
print(total)    # -> 6.0
```

> Nota: a veces los decimales salen "raros", como `0.1 + 0.2`, que da `0.30000000000000004`. No es culpa tuya: es cómo guardan los ordenadores los decimales. Por eso a veces se redondea con `round(numero, 2)`.

## Comparaciones y booleanos
Una **comparación** es una pregunta cuya respuesta es `True` (verdadero) o `False` (falso). Su resultado es, por tanto, un valor de tipo `bool`.

```python
5 > 3       # -> True    mayor que
5 < 3       # -> False   menor que
5 >= 5      # -> True    mayor o igual
4 <= 3      # -> False   menor o igual
5 == 5      # -> True    ¿son iguales?  (dos signos =)
5 != 3      # -> True    ¿son distintos?
"a" == "A"  # -> False   (mayúsculas y minúsculas cuentan)
```

**Muy importante:** un solo `=` **asigna** (guarda un valor); dos `==` **comparan** (preguntan si son iguales). Confundirlos es el error más típico del principiante.
Como una comparación ya produce `True` o `False`, puedes guardar su resultado directamente en una variable, sin escribir `True` a mano:

```python
saldo = 50
puede_pagar = saldo >= 30
print(puede_pagar)   # -> True
```

Los booleanos se combinan con tres palabras:

- `and`: verdadero solo si **los dos** lados son verdaderos. `True and False` -> `False`.
- `or`: verdadero si **al menos uno** es verdadero. `True or False` -> `True`.
- `not`: le da la vuelta. `not True` -> `False`.

```python
edad = 25
tiene_carnet = True
puede_conducir = edad >= 18 and tiene_carnet   # -> True
```

## Texto (str) y sus métodos
Un texto es una secuencia de caracteres (letras, números, espacios, símbolos). Algunas cosas que se pueden hacer con textos:

```python
"hola" + " " + "mundo"    # -> 'hola mundo'   (+ une textos: se llama concatenar)
"ja" * 3                  # -> 'jajaja'
len("hola")               # -> 4               (len = longitud: cuántos caracteres)
"hola" + 5                # -> ERROR: no se puede sumar texto y número
"hola" + str(5)           # -> 'hola5'         (str() convierte a texto)
int("42") + 1             # -> 43              (int() convierte texto a entero)
```

Un **método** es una función que "pertenece" a un valor y se escribe pegada a él con un punto: `valor.metodo()`. Los paréntesis del final son obligatorios: son los que dicen "hazlo ahora".

> Analogía: si un texto fuera un aparato, sus métodos serían sus botones: "ponte en mayúsculas", "quítate los espacios"...

Los métodos de texto más útiles:

```python
"Hola".upper()                          # -> 'HOLA'          todo a mayúsculas
"Hola".lower()                          # -> 'hola'          todo a minúsculas
"   hola   ".strip()                    # -> 'hola'          quita espacios de los extremos
"hola mundo".replace("hola", "adiós")   # -> 'adiós mundo'
"a,b,c".split(",")                      # -> ['a', 'b', 'c'] trocea por la coma (da una lista)
"hola".startswith("ho")                 # -> True
```

Los métodos **no modifican el texto original**: devuelven uno nuevo. Si quieres quedarte con el resultado, guárdalo en una variable:

```python
nombre = "  ana  "
nombre.strip()             # crea 'ana' pero no lo guarda en ningún sitio
print(nombre)              # -> '  ana  '   (sigue igual)
limpio = nombre.strip()
print(limpio)              # -> 'ana'
```

Se pueden **encadenar** métodos: el resultado del primero recibe el segundo, de izquierda a derecha.

```python
"  hola  ".strip().upper()   # -> 'HOLA'
# paso 1: "  hola  ".strip()  -> 'hola'
# paso 2: 'hola'.upper()      -> 'HOLA'
```

Cuidado: los nombres de los métodos son los de Python. En otros lenguajes (como JavaScript) existe `.trim()` para quitar espacios, pero en Python se llama `.strip()`.

## f-strings: meter variables dentro de un texto
Muchas veces quieres construir un texto que incluya el valor de una variable, por ejemplo un prompt para un modelo: "Resume este documento en 50 palabras". Para eso existen las **f-strings** (cadenas con formato).
Se escriben poniendo una `f` justo antes de las comillas, y dentro del texto pones entre llaves `{}` el nombre de la variable. Python sustituye cada `{...}` por el valor de lo que hay dentro.

```python
ciudad = "Sevilla"
grados = 31
frase = f"En {ciudad} hace {grados} grados"
print(frase)     # -> En Sevilla hace 31 grados
```

Dentro de las llaves puedes poner cualquier cálculo. A cualquier trozo de código que produce un valor se le llama **expresión**:

```python
precio = 20
print(f"Con IVA: {precio * 1.21}")   # -> Con IVA: 24.2
print(f"Nombre: {'ana'.upper()}")    # -> Nombre: ANA
```

Sin la `f`, las llaves se quedan tal cual, como texto normal:

```python
print("En {ciudad} hace calor")      # -> En {ciudad} hace calor   (¡falta la f!)
```

¿Por qué usar f-strings en vez de escribir el texto entero a mano? Porque si cambia el valor de la variable, el texto se actualiza solo. En IA construirás casi todos los prompts así: `f"Traduce al inglés: {texto_usuario}"`.

## Comentarios
Todo lo que va después de `#` en una línea es un **comentario**: Python lo ignora. Sirve para dejar notas a las personas que leen el código (incluido tu yo del futuro).

```python
precio = 20   # en euros, sin IVA
# Esta línea entera es un comentario y no hace nada
```

## Errores típicos
Cuando algo falla, Python muestra un mensaje (llamado *traceback*) cuya **última línea** tiene la forma `TipoDeError: explicación`. Esa última línea es lo primero que hay que leer. Los más habituales en esta lección:

| Mensaje de error | Qué significa | Cómo suele pasar |
|---|---|---|
| `NameError: name 'gpt' is not defined` | Usas un nombre que Python no conoce | Olvidaste las comillas de un texto, escribiste mal el nombre de una variable o la usas antes de crearla |
| `SyntaxError: invalid syntax` | La línea no está bien escrita | Falta un paréntesis, sobra un símbolo, o usaste `=` donde no toca |
| `SyntaxError: unterminated string literal` | Abriste comillas y no las cerraste | `"gpt-4o` sin la comilla final |
| `TypeError: can only concatenate str (not "int") to str` | Intentas unir texto y número con `+` | `"Tokens: " + 1000`. Usa una f-string o `str(1000)` |
| `AttributeError: 'str' object has no attribute 'trim'` | Ese método no existe para ese tipo | Usaste un nombre de otro lenguaje (`.trim()` en vez de `.strip()`) o lo escribiste mal |
| `NameError: name 'true' is not defined` | `true` en minúscula no existe | Escribe `True`, `False` y `None` con mayúscula inicial |

Otros fallos que **no dan error** pero producen un resultado incorrecto:

- Olvidar la `f` de la f-string: el texto sale con las llaves literales, como `{modelo}`.
- Escribir `0.7` entre comillas: es un texto, no un número, y el test de tipo fallará.
- Escribir `0,7` en lugar de `0.7`: Python no da error, pero crea una tupla (dos valores, 0 y 7), no un decimal.
- Escribir el resultado a mano (`"Usando gpt-4o..."`) en lugar de usar las variables: hoy funciona, pero si cambias la variable el texto queda mal.
- Escribir `.upper` sin paréntesis: no ejecuta el método, solo lo "nombra".
- Dejar espacios de más dentro de una f-string: `f"Usando  {modelo}"` (con dos espacios) ya no es igual al texto pedido.

---
## Tu ejercicio, paso a paso
Abre `ejercicio.py` en esta carpeta. Cada tarea tiene un número. Donde haya un `None`, sustitúyelo por tu código. Cuando termines, ejecuta `python aprender.py comprobar 1`. Si te atascas, `python aprender.py pista 1` te da pistas, cada vez más concretas.

### 1. La variable `modelo`
Te pide crear una variable que guarde el **texto** con el nombre del modelo de IA. Usa lo visto en *Variables* y en *Valores y tipos*: un texto va entre comillas.
Ejemplo parecido: `asistente = "claude"`. Fíjate en que el nombre de la variable va sin comillas y el valor, con comillas.

### 2. La variable `temperatura`
La **temperatura** es un ajuste de los modelos de lenguaje: un número, normalmente entre 0 y 2; cuanto más alto, más "creativas" (y menos predecibles) son las respuestas. Aquí te piden un **decimal** (`float`).
Ejemplo parecido: `precio = 2.5`. Recuerda: punto, no coma, y sin comillas.

### 3. La variable `max_tokens`
Un **token** es un trozo de palabra (más o menos tres cuartos de una palabra). Los modelos cobran y limitan las respuestas por tokens. `max_tokens` es el máximo que dejas que escriba el modelo. Te piden un **entero** (`int`).
Ejemplo parecido: `intentos_maximos = 3`. Sin decimales y sin comillas.

### 4. El texto `mensaje` con una f-string
Tienes que construir el texto indicado **usando las variables** `modelo` y `temperatura` dentro de una f-string, no copiando el texto. Concepto: *f-strings*. Revisa espacios y mayúsculas: tiene que coincidir letra por letra.
Ejemplo parecido: con `ciudad = "Sevilla"` y `grados = 31`, harías `informe = f"Hoy en {ciudad} hay {grados} grados"`. Tú haz lo mismo con tus variables y con la frase que pide el ejercicio.

### 5. El cálculo `coste`
Los proveedores de IA cobran por cada 1000 tokens. Si cada 1000 tokens cuestan 0.005 dólares, el coste de `max_tokens` tokens se calcula dividiendo los tokens entre 1000 (cuántos "paquetes de mil" hay) y multiplicando por el precio del paquete. Concepto: *Operaciones con números* usando una variable.
Ejemplo parecido: si cada 100 gramos de queso cuestan 1.5 euros y tienes `gramos = 300`, el coste sería `gramos / 100 * 1.5` -> `4.5`. Adapta la idea a tokens, 1000 y 0.005.

### 6. El booleano `es_creativo`
Te piden un `True` o `False` que diga si la temperatura es mayor que 0.5. Concepto: *Comparaciones y booleanos*. No escribas `True` a mano: escribe la comparación y deja que Python calcule el resultado.
Ejemplo parecido: `es_caro = precio > 100`. Si `precio` vale 2.5, `es_caro` vale `False`.

### 7. El texto `titulo`, limpio y en mayúsculas
Partes de un texto con espacios sobrantes a los lados. Tienes que quitarlos y pasarlo a mayúsculas, encadenando dos métodos de texto. Concepto: *Texto (str) y sus métodos*, en especial el apartado de encadenar. Ojo con el nombre exacto del método de Python que quita espacios (no es el de otros lenguajes).
Ejemplo parecido: `"  hola mundo  ".strip().lower()` -> `'hola mundo'`. Tú necesitas mayúsculas en vez de minúsculas.

> Cuando todos los tests pasen, ya sabrás guardar datos, calcular con ellos y construir prompts: la base de cualquier programa de IA.
