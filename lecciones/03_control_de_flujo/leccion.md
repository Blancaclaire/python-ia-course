# Lección 3 · Condicionales, bucles y comprensiones

## Qué es el "flujo" de un programa
Hasta ahora tus programas eran una lista de instrucciones que se ejecutaban **todas, una vez y en orden**. Pero los programas útiles necesitan dos cosas más:

- **Decidir**: hacer una cosa u otra según la situación. "Si el usuario pide el tiempo, llama a la herramienta del tiempo; si no, responde normal." Esto se hace con **condicionales** (`if`).
- **Repetir**: hacer lo mismo con muchos datos o varias veces. "Para cada mensaje de la conversación, cuenta sus tokens." Esto se hace con **bucles** (`for` y `while`).

El **flujo de control** es el camino que sigue Python por tu código: qué líneas ejecuta, cuáles se salta y cuáles repite.

## Por qué importa para IA
Un agente de IA es, en el fondo, un bucle con decisiones dentro: «mientras el modelo pida usar herramientas, ejecútalas y devuélvele el resultado; cuando dé la respuesta final, para». Recorrer mensajes, filtrar resultados de una búsqueda, reintentar una llamada que ha fallado... todo son `if`, `for` y `while`.

## La indentación ES la sintaxis
En Python, para indicar qué líneas van "dentro" de un `if` o de un bucle, se usan **dos puntos `:`** al final de la línea que abre el bloque y una **sangría** (espacios al principio) en las líneas de dentro. Esta sangría se llama **indentación** y lo normal son **4 espacios** (el editor los pone al pulsar Tab).
Un **bloque** es el grupo de líneas con la misma sangría que van juntas. El bloque termina cuando vuelves a escribir sin sangría.

```python
edad = 20
if edad >= 18:
    print("Eres mayor de edad")     # dentro del if (4 espacios)
    print("Puedes votar")           # también dentro
print("Fin")                        # fuera: se ejecuta siempre
# -> Eres mayor de edad
# -> Puedes votar
# -> Fin
```

> Analogía: la sangría es como el sangrado de un índice de un libro: lo que está "metido hacia dentro" pertenece al apartado de arriba.

En otros lenguajes se usan llaves `{}`; en Python la sangría no es decoración, es obligatoria.

## if / elif / else: tomar decisiones
`if` significa "si". Ejecuta su bloque **solo si** la condición es `True`. La **condición** es cualquier expresión que dé verdadero o falso, normalmente una comparación (lección 1).

```python
saldo = 30
if saldo > 0:
    print("Tienes dinero")     # -> Tienes dinero
```

`else` ("si no") da un camino alternativo cuando la condición es falsa. `elif` (abreviatura de "else if", "si no, si...") permite encadenar varias condiciones. Python las comprueba **de arriba abajo** y ejecuta **solo la primera** que sea verdadera; las demás se saltan.

```python
nota = 7.5
if nota >= 9:
    resultado = "sobresaliente"
elif nota >= 7:
    resultado = "notable"        # 7.5 >= 9 es False, 7.5 >= 7 es True -> entra aquí
elif nota >= 5:
    resultado = "aprobado"       # aunque también sería True, ya no se mira
else:
    resultado = "suspenso"
print(resultado)                 # -> notable
```

Por eso el **orden importa**: pon primero la condición más exigente. Si pusieras primero `nota >= 5`, un 9.5 saldría "aprobado".
Reglas: siempre empieza por `if`; puede haber tantos `elif` como quieras (o ninguno); `else` es opcional, va al final y no lleva condición.

## for: recorrer una colección
**Iterar** significa recorrer los elementos de una colección uno a uno. El bucle `for` hace eso: para cada elemento, lo guarda en una variable y ejecuta el bloque. A cada repetición se le llama **vuelta** o **iteración**.

```python
for fruta in ["manzana", "pera", "uva"]:
    print(fruta)
# -> manzana
# -> pera
# -> uva
```

Se lee: «**para cada** `fruta` **en** la lista, haz esto». `fruta` es una variable que inventas tú; en cada vuelta vale un elemento distinto. Elige un nombre que tenga sentido (`for mensaje in mensajes`, `for m in mensajes`).
Si los elementos son diccionarios, dentro del bucle accedes a sus claves como siempre:

```python
pedidos = [{"cliente": "Ana", "total": 30}, {"cliente": "Luis", "total": 45}]
for p in pedidos:
    print(p["cliente"])
# -> Ana
# -> Luis
```

### range: repetir con números
`range(...)` genera una secuencia de números enteros. Como con las rebanadas, el final **no se incluye**.

```python
list(range(5))          # -> [0, 1, 2, 3, 4]        (de 0 a 4: cinco números)
list(range(2, 6))       # -> [2, 3, 4, 5]           (del 2 al 5)
list(range(0, 10, 3))   # -> [0, 3, 6, 9]           (el tercer número es el salto o "paso")
list(range(1, 11, 2))   # -> [1, 3, 5, 7, 9]        (los impares del 1 al 10)
```

(`list(...)` convierte el `range` en una lista para poder verlo.) Se usa mucho con `for`:

```python
for i in range(3):
    print("Intento", i)
# -> Intento 0
# -> Intento 1
# -> Intento 2
```

### Recorrer un diccionario
Con `.items()` obtienes en cada vuelta la clave y el valor a la vez:

```python
precios = {"cafe": 1.5, "te": 1.2}
for producto, precio in precios.items():
    print(producto, precio)
# -> cafe 1.5
# -> te 1.2
```

## El patrón "acumular"
Uno de los usos más comunes de un bucle es **ir sumando** (o juntando) algo. Se crea una variable **antes** del bucle con un valor inicial (el **acumulador**) y dentro del bucle se le va añadiendo.

```python
total = 0                     # 1) empieza en 0, ANTES del bucle
for precio in [3, 5, 2]:
    total = total + precio    # 2) en cada vuelta suma el precio actual
print(total)                  # -> 10
# vuelta 1: total = 0 + 3 -> 3
# vuelta 2: total = 3 + 5 -> 8
# vuelta 3: total = 8 + 2 -> 10
```

`total += precio` es una forma corta de escribir `total = total + precio`. Igual existen `-=`, `*=` (multiplicar y guardar) y `/=`.
El mismo patrón sirve para construir una lista: empiezas con una lista vacía y vas haciendo `.append`:

```python
grandes = []
for n in [4, 15, 8, 23]:
    if n > 10:
        grandes.append(n)     # un if DENTRO del for: más sangría
print(grandes)                # -> [15, 23]
```

Fíjate en la doble sangría: la línea del `append` está dentro del `if`, que a su vez está dentro del `for`.

### El operador % para saber si un número es par
`%` da el resto de una división. Un número es par si al dividirlo entre 2 el resto es 0:

```python
8 % 2 == 0     # -> True   (8 es par)
7 % 2 == 0     # -> False  (7 es impar)
9 % 3 == 0     # -> True   (9 es múltiplo de 3)
```

## while: repetir mientras algo sea cierto
`while` significa "mientras". Repite su bloque **una y otra vez mientras la condición sea `True`**. Antes de cada vuelta vuelve a comprobarla; en cuanto sea `False`, sale.
Se usa cuando no sabes de antemano cuántas vueltas harán falta.

```python
dinero = 10
dias = 0
while dinero < 50:
    dinero = dinero + 15
    dias += 1
print(dinero, dias)    # -> 55 3
# comprobación 10 < 50 sí -> dinero 25, dias 1
# comprobación 25 < 50 sí -> dinero 40, dias 2
# comprobación 40 < 50 sí -> dinero 55, dias 3
# comprobación 55 < 50 NO -> sale
```

**Cuidado con el bucle infinito**: si dentro del bloque nada hace que la condición acabe siendo falsa, el programa se queda repitiendo para siempre. Si te pasa, pulsa `Ctrl+C` en la terminal para pararlo.

### Backoff exponencial: un caso real
Cuando una API de IA falla por exceso de peticiones, lo correcto es esperar y reintentar, **duplicando la espera** cada vez (1 s, 2 s, 4 s, 8 s...) para no saturarla. Eso se llama *backoff exponencial* y se escribe con un `while` y `*= 2`. En el ejercicio lo simularás sin esperar de verdad.

## break y continue
- `break` sale del bucle inmediatamente, aunque queden elementos.
- `continue` se salta el resto de la vuelta actual y pasa a la siguiente.

```python
for n in [1, 2, 3, 4, 5]:
    if n == 2:
        continue       # se salta el 2
    if n == 4:
        break          # al llegar al 4, termina
    print(n)
# -> 1
# -> 3
```

## Comprensiones: bucles en una línea
Crear una lista nueva a partir de otra es tan común que Python tiene una forma corta: la **comprensión de lista**. Es un `for` metido dentro de corchetes.

```python
numeros = [1, 2, 3, 4]

# Forma larga
dobles = []
for n in numeros:
    dobles.append(n * 2)

# Comprensión: hace exactamente lo mismo
dobles = [n * 2 for n in numeros]      # -> [2, 4, 6, 8]
```

Se lee: «dame `n * 2` **para cada** `n` **en** `numeros`». La primera parte (`n * 2`) es lo que quieres guardar de cada elemento.
Puedes añadir un `if` al final para **filtrar** (quedarte solo con algunos):

```python
[n for n in numeros if n > 2]               # -> [3, 4]
[n * 10 for n in numeros if n % 2 == 0]     # -> [20, 40]
nombres = ["ana", "luis", "eva"]
[len(x) for x in nombres]                   # -> [3, 4, 3]
[x.upper() for x in nombres if len(x) == 3] # -> ['ANA', 'EVA']
```

Esquema general: `[lo_que_quiero for elemento in coleccion if condicion]`. El `if` es opcional.
Con diccionarios dentro funciona igual. Puedes guardar una clave distinta de la que usas para filtrar:

```python
pedidos = [{"cliente": "Ana", "total": 30}, {"cliente": "Luis", "total": 45}]
[p["cliente"] for p in pedidos if p["total"] > 40]    # -> ['Luis']
```

También existen comprensiones de diccionario, con llaves y `clave: valor`:

```python
{p: len(p) for p in ["hola", "mcp"]}    # -> {'hola': 4, 'mcp': 3}
```

Las verás muchísimo en código de IA, por ejemplo para quedarte solo con los mensajes del usuario.

## Valores "verdaderos" y "falsos"
En un `if` no hace falta que la condición sea exactamente `True` o `False`. Python considera **falsos** estos valores: `0`, `0.0`, `""` (texto vacío), `[]` (lista vacía), `{}` (dict vacío) y `None`. Todo lo demás cuenta como verdadero.

```python
mensajes = []
if mensajes:
    print("Hay mensajes")
else:
    print("Lista vacía")     # -> Lista vacía
```

Por eso `if mensajes:` significa «si la lista no está vacía», y `if not texto:` significa «si el texto está vacío».

## Errores típicos

| Mensaje de error | Qué significa | Cómo suele pasar |
|---|---|---|
| `SyntaxError: expected ':'` | Falta el `:` al final de `if`, `elif`, `else`, `for` o `while` | `if temperatura > 1` sin los dos puntos |
| `IndentationError: expected an indented block after 'if' statement on line 3` | Después de los `:` la línea siguiente debe llevar sangría | Escribiste el contenido del `if` pegado a la izquierda |
| `IndentationError: unexpected indent` | Hay sangría donde no toca | Una línea suelta con espacios al principio sin un `if`/`for` encima |
| `IndentationError: unindent does not match any outer indentation level` | Las sangrías no cuadran | Mezclar 3 y 4 espacios, o tabuladores y espacios |
| `SyntaxError: invalid syntax` en un `elif` o `else` | No están justo debajo de un `if` | Un `else` sin `if` antes, o con distinta sangría que su `if` |
| `TypeError: unsupported operand type(s) for +=: 'int' and 'dict'` | Intentas sumar un diccionario entero | En el acumulador sumaste `m` en lugar de `m["tokens"]` |
| `KeyError: 'token'` | La clave no existe | Clave mal escrita: el dato se llama `"tokens"` |

Fallos que no dan error pero dan mal resultado:

- **Acumulador dentro del bucle**: si escribes `total = 0` dentro del `for`, se reinicia en cada vuelta.
- **Orden de los `elif`**: si la condición más general va primero, las siguientes nunca se alcanzan.
- **`range` sin el final incluido**: `range(20)` llega solo hasta 19. Para incluir el 20 necesitas `range(21)`.
- **Bucle `while` que nunca termina**: olvidar actualizar la variable de la condición. Para con `Ctrl+C`.
- **Usar `=` en lugar de `==`** dentro de una condición: `if n % 2 = 0:` da `SyntaxError`.
- **Confundir el `if` de la comprensión con el `if` del `elif`**: en una comprensión el `if` va al final y no lleva `:`.

---
## Tu ejercicio, paso a paso
En `ejercicio.py` hay unos **datos de partida** al principio (`palabras`, `mensajes`, `temperatura`): no los cambies, úsalos. Luego ejecuta `python aprender.py comprobar 3`.
Mira bien `mensajes`: es una lista de diccionarios, cada uno con las claves `"contenido"` (el texto) y `"tokens"` (cuánto ocupa). Es una versión simplificada del historial de un chat.

### 1. La lista `pares`
Ya tienes `pares = []` (una lista vacía, tu acumulador). Debajo escribe un bucle que recorra los números del 0 al 20, **ambos incluidos**, y añada a la lista solo los pares. Conceptos: *range*, *el operador %*, *el patrón acumular* con `.append`. Recuerda que el final de `range` no se incluye.
Ejemplo parecido (múltiplos de 5 hasta 30):

```python
multiplos = []
for n in range(31):
    if n % 5 == 0:
        multiplos.append(n)
# multiplos -> [0, 5, 10, 15, 20, 25, 30]
```

Alternativa: `range` con tres números (inicio, fin, paso) ya salta de dos en dos.

### 2. `longitudes` con una comprensión
Sustituye el `None` por una comprensión de lista que dé, para cada palabra de `palabras`, su número de letras con `len`. Concepto: *Comprensiones*. El resultado esperado es una lista de enteros.
Ejemplo parecido: `[x.upper() for x in ["sí", "no"]]` -> `['SÍ', 'NO']`. Tú en vez de `.upper()` quieres la longitud.

### 3. `total_tokens`
Ya tienes `total_tokens = 0`. Debajo, recorre `mensajes` con un `for` y suma a `total_tokens` el valor de la clave `"tokens"` de cada mensaje. Concepto: *El patrón acumular* con diccionarios. Debe dar un entero (583).
Ejemplo parecido:

```python
total_euros = 0
for p in pedidos:
    total_euros += p["total"]
```

En IA esto sirve para saber cuánto vas a gastar o si la conversación cabe en el límite del modelo.

### 4. `largos` con una comprensión con filtro
Sustituye el `None` por una comprensión que guarde el **texto** (`"contenido"`) de los mensajes que tengan **más de 100 tokens**. Concepto: *Comprensiones* con `if`. Fíjate: lo que guardas (el contenido) es una clave distinta de la que usas para filtrar (los tokens).
Ejemplo parecido: `[p["cliente"] for p in pedidos if p["total"] > 40]` -> `['Luis']`.

### 5. `etiqueta`
Sustituye la línea `etiqueta = None` por un `if` / `elif` / `else` que asigne a `etiqueta` uno de tres textos según `temperatura`. Concepto: *if / elif / else* y el orden de las condiciones. En cada rama hay una asignación `etiqueta = "..."` con sangría. Con la temperatura dada (1.2) debe salir `"creativo"`.
Ejemplo parecido:

```python
if velocidad > 120:
    aviso = "multa"
elif velocidad > 90:
    aviso = "precaución"
else:
    aviso = "ok"
```

### 6. Backoff con `while`
Ya tienes `espera = 1` e `intentos = 0`. Debajo escribe un `while` que, mientras `espera` sea menor que 100, **duplique** `espera` y **sume 1** a `intentos`. Concepto: *while* y *backoff exponencial*. Al terminar, `espera` debe valer 128 e `intentos` 7 (1, 2, 4, 8, 16, 32, 64, 128: siete duplicaciones).
Ejemplo parecido (triplicar hasta pasar de 50):

```python
nivel = 1
pasos = 0
while nivel < 50:
    nivel *= 3
    pasos += 1
# nivel -> 81, pasos -> 4
```

Las dos líneas de dentro del `while` deben tener la misma sangría.
