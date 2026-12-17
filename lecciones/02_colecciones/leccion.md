# Lección 2 · Listas, diccionarios y demás colecciones

## Qué es una colección
En la lección 1 cada variable guardaba **un solo valor**: un texto, un número... Pero en la vida real casi siempre manejamos **grupos de datos**: la lista de mensajes de un chat, la configuración de un modelo con varios ajustes, los resultados de una búsqueda.
Una **colección** es un valor que contiene otros valores dentro. A cada valor de dentro se le llama **elemento**. Python tiene cuatro colecciones básicas:

| Colección | Se escribe con | Ejemplo | Idea clave |
|---|---|---|---|
| Lista (`list`) | corchetes `[ ]` | `["a", "b", "c"]` | ordenada, se puede modificar |
| Diccionario (`dict`) | llaves `{ }` con pares `clave: valor` | `{"model": "gpt-4o"}` | buscas por nombre (clave), no por posición |
| Tupla (`tuple`) | paréntesis `( )` | `(3, 4)` | como una lista pero no se puede modificar |
| Conjunto (`set`) | llaves `{ }` sin `:` | `{"a", "b"}` | sin repetidos y sin orden |

## Por qué importa para IA
Cuando hablas con un modelo de lenguaje por programa, la conversación se envía como **una lista de diccionarios**. Cada diccionario es un mensaje con dos datos: quién habla (`role`) y qué dice (`content`).

```python
[
    {"role": "system", "content": "Eres un asistente"},
    {"role": "user", "content": "Hola"},
]
```

- `"system"` es el mensaje de sistema: las instrucciones generales que le das al modelo.
- `"user"` es lo que escribe la persona.
- `"assistant"` (lo verás más adelante) es lo que responde el modelo.

Además, casi todos los datos que intercambian las APIs (servicios a los que tu programa pide cosas por internet), los servidores MCP y las bases de datos tienen formato **JSON**, que en Python se convierte exactamente en listas y diccionarios. Si dominas estas dos colecciones, entiendes el 80 % de los datos de IA.

## Listas (`list`): ordenadas y modificables
Una **lista** es una fila de valores en un orden concreto. Se escribe entre corchetes `[]`, con los elementos separados por comas.

> Analogía: una lista es como la lista de la compra numerada, o los vagones de un tren: cada elemento ocupa una posición y el orden importa.

```python
frutas = ["manzana", "pera", "uva"]
vacia = []                          # una lista sin nada dentro
mezcla = ["hola", 3, 0.5, True]     # puede mezclar tipos (aunque no es lo habitual)
len(frutas)                         # -> 3   (cuántos elementos tiene)
```

### Índices: acceder por posición
Cada elemento tiene un número de posición llamado **índice**. **Se empieza a contar en 0**, no en 1. Para leer un elemento escribes el nombre de la lista y el índice entre corchetes.

| Elemento | `"manzana"` | `"pera"` | `"uva"` |
|---|---|---|---|
| Índice desde el principio | 0 | 1 | 2 |
| Índice desde el final | -3 | -2 | -1 |

```python
frutas[0]       # -> 'manzana'   (el primero)
frutas[1]       # -> 'pera'
frutas[2]       # -> 'uva'
frutas[-1]      # -> 'uva'       (-1 = el último, cuente lo que cuente la lista)
frutas[-2]      # -> 'pera'      (el penúltimo)
frutas[3]       # -> ERROR: IndexError, no hay posición 3
```

El truco de `-1` es muy útil: te da el último elemento sin tener que saber cuántos hay. En IA lo usarás para coger "el último mensaje de la conversación".

### Rebanadas: un trozo de la lista
Una **rebanada** (*slice*) saca varios elementos seguidos con `[inicio:fin]`. Incluye el inicio pero **no** el fin.

```python
numeros = [10, 20, 30, 40, 50]
numeros[0:2]    # -> [10, 20]      (posiciones 0 y 1; la 2 no entra)
numeros[1:4]    # -> [20, 30, 40]
numeros[:3]     # -> [10, 20, 30]  (sin inicio = desde el principio)
numeros[2:]     # -> [30, 40, 50]  (sin fin = hasta el final)
numeros[-2:]    # -> [40, 50]      (los dos últimos)
```

### Modificar una lista
Las listas tienen **métodos** (recuerda: funciones pegadas a un valor con un punto) para cambiarlas. A diferencia de los métodos de texto, estos **modifican la lista en el sitio** y no hace falta guardar el resultado.

```python
frutas = ["manzana", "pera"]
frutas.append("kiwi")        # añade al final
print(frutas)                # -> ['manzana', 'pera', 'kiwi']
frutas.insert(0, "fresa")    # mete "fresa" en la posición 0
print(frutas)                # -> ['fresa', 'manzana', 'pera', 'kiwi']
frutas.remove("pera")        # quita el primer elemento con ese valor
print(frutas)                # -> ['fresa', 'manzana', 'kiwi']
frutas[0] = "mango"          # cambia el elemento de la posición 0
print(frutas)                # -> ['mango', 'manzana', 'kiwi']
"kiwi" in frutas             # -> True    (¿está dentro?)
"pera" in frutas             # -> False
```

Atención: `.append(...)` devuelve `None`. Por eso **no** se escribe `frutas = frutas.append("kiwi")`: perderías la lista y te quedaría `None`. Se escribe en una línea sola: `frutas.append("kiwi")`.

## Diccionarios (`dict`): pares clave → valor
Un **diccionario** guarda datos con **nombre**. Cada dato es un par `clave: valor`. La **clave** es la etiqueta (casi siempre un texto) y el **valor** es el dato. Se escribe entre llaves `{}`, con dos puntos entre clave y valor, y comas entre pares.

> Analogía: un diccionario de verdad. Buscas la palabra (clave) y obtienes su definición (valor). O la ficha de un contacto en el móvil: "nombre" → "Ana", "teléfono" → "600...".

```python
persona = {"nombre": "Ana", "edad": 30, "ciudad": "Bilbao"}
persona["nombre"]       # -> 'Ana'     (se accede por la clave, entre corchetes)
persona["edad"]         # -> 30
len(persona)            # -> 3         (cuántos pares tiene)
```

En una lista preguntas "¿qué hay en la posición 2?"; en un diccionario preguntas "¿qué hay en la clave `nombre`?". Las claves no se repiten: si asignas una clave que ya existe, se sustituye su valor.

### Añadir y cambiar
La misma sintaxis sirve para añadir una clave nueva o cambiar una existente:

```python
persona["email"] = "ana@ejemplo.com"   # no existía: se añade
persona["edad"] = 31                   # ya existía: se cambia
print(persona)
# -> {'nombre': 'Ana', 'edad': 31, 'ciudad': 'Bilbao', 'email': 'ana@ejemplo.com'}
```

### Leer sin romper: `.get()`
Si pides una clave que no existe con corchetes, Python da error. El método `.get()` devuelve `None` (o el valor por defecto que le digas) en lugar de fallar:

```python
persona["telefono"]            # -> ERROR: KeyError: 'telefono'
persona.get("telefono")        # -> None
persona.get("telefono", "-")   # -> '-'      (valor por defecto)
"nombre" in persona            # -> True     (in pregunta por las CLAVES)
"Ana" in persona               # -> False    (los valores no cuentan)
```

### Recorrer claves y valores
```python
persona = {"nombre": "Ana", "edad": 31}
persona.keys()      # -> dict_keys(['nombre', 'edad'])
persona.values()    # -> dict_values(['Ana', 31])
persona.items()     # -> dict_items([('nombre', 'Ana'), ('edad', 31)])
```

Los usarás con bucles en la lección 3.

## Colecciones dentro de colecciones (anidar)
Un elemento de una lista puede ser un diccionario, y el valor de un diccionario puede ser una lista. A esto se le llama **anidar**. Para llegar a un dato de dentro, encadenas corchetes, **de fuera hacia dentro**, igual que abrir cajas dentro de cajas.

```python
pedidos = [
    {"cliente": "Ana", "total": 30},
    {"cliente": "Luis", "total": 45},
]
pedidos[0]               # -> {'cliente': 'Ana', 'total': 30}
pedidos[0]["cliente"]    # -> 'Ana'
pedidos[1]["total"]      # -> 45
pedidos[-1]["cliente"]   # -> 'Luis'
```

Léelo así: `pedidos[1]["total"]` = «de la lista `pedidos`, el elemento de la posición 1 (que es un diccionario), y de ese diccionario, la clave `total`».
También puedes meter una variable dentro de una colección. Se mete su valor:

```python
ana = {"cliente": "Ana", "total": 30}
pedidos = [ana, {"cliente": "Luis", "total": 45}]
pedidos[0]["total"]      # -> 30
```

## Tuplas y conjuntos (breve)
Una **tupla** es como una lista pero **inmutable**: una vez creada no se puede cambiar. Se usa para grupos fijos de datos, como unas coordenadas.

```python
punto = (3, 4)
punto[0]        # -> 3
punto[0] = 5    # -> ERROR: TypeError, las tuplas no se modifican
```

Un **conjunto** (`set`) guarda valores **sin repetidos** y **sin orden** (no tiene índices). Es perfecto para eliminar duplicados. Se crea con llaves sin `:` o convirtiendo otra colección con `set(...)`:

```python
colores = {"rojo", "azul", "rojo"}   # -> {'rojo', 'azul'}   (el repetido desaparece)
set([1, 2, 2, 3, 1])                 # -> {1, 2, 3}
set("banana")                        # -> {'b', 'a', 'n'}    (el orden puede variar)
vacio = set()                        # ojo: {} sin nada es un dict vacío, no un set
```

`set(...)`, `list(...)`, `str(...)`, `int(...)` son **funciones de conversión**: reciben un valor y devuelven uno equivalente de otro tipo.

## Mutable vs inmutable
**Mutable** significa "que se puede modificar después de crearlo". Listas, diccionarios y conjuntos son mutables. Textos (`str`), números y tuplas son **inmutables**: sus "modificaciones" en realidad crean un valor nuevo.
Una consecuencia importante: `b = a` **no copia** una lista. Hace que los dos nombres apunten a la **misma** lista, como dos etiquetas pegadas a la misma caja.

```python
a = [1, 2]
b = a
b.append(3)
print(a)        # -> [1, 2, 3]   ¡a también cambió!
c = a.copy()    # esta sí es una copia independiente
c.append(4)
print(a)        # -> [1, 2, 3]   a no cambia
```

## Errores típicos

| Mensaje de error | Qué significa | Cómo suele pasar |
|---|---|---|
| `IndexError: list index out of range` | Pides una posición que no existe | Olvidas que se cuenta desde 0: una lista de 4 elementos tiene índices 0 a 3 |
| `KeyError: 'contenido'` | Esa clave no está en el diccionario | Clave mal escrita, en otro idioma (`"contenido"` vs `"content"`) o con otra mayúscula |
| `TypeError: list indices must be integers or slices, not str` | Usas un texto como índice de una lista | Escribiste `conversacion["content"]` sin elegir antes la posición: primero `[1]`, luego `["content"]` |
| `AttributeError: 'NoneType' object has no attribute 'append'` | La variable vale `None` | Hiciste `lista = lista.append(x)`, que guarda `None` |
| `AttributeError: 'dict' object has no attribute 'append'` | Los diccionarios no tienen `.append` | Para añadir a un dict se usa `d["clave"] = valor` |
| `SyntaxError: '{' was never closed` | Te falta cerrar una llave (o corchete) | Revisa que cada `{` y `[` tenga su pareja |
| `SyntaxError: invalid syntax. Perhaps you forgot a comma?` | Falta una coma entre elementos | `["a" "b"]` o `{"role": "user" "content": "Hola"}` |

Fallos que no dan error pero producen un resultado incorrecto:

- Escribir `frutas[1]` pensando que es el primero: el primero es `frutas[0]`.
- Hacer `.append` dos veces sin querer (por ejecutar una celda o línea repetida): la lista tendrá un elemento de más.
- Escribir `"content"` como `"contenido"` o `"Content"`: las claves deben coincidir letra por letra.
- Crear un dict con `=` en vez de `:`: `{"model" = "gpt-4o"}` da `SyntaxError`.

---
## Tu ejercicio, paso a paso
Abre `ejercicio.py`. Sustituye cada `None` o `...` por tu código y ejecuta `python aprender.py comprobar 2`. Las pistas (`python aprender.py pista 2`) van de más general a más concreta.

### 1. La lista `modelos`
Crea una lista con tres textos, en el orden indicado. Concepto: *Listas*. Corchetes por fuera, cada texto entre comillas y comas entre ellos.
Ejemplo parecido: `herramientas = ["buscar", "calcular", "traducir"]`.

### 2. Añadir `"mistral"` al final
Usa el método de lista que añade al final, en una línea propia. Concepto: *Modificar una lista*. Recuerda que no se reasigna (`modelos = ...`), solo se llama al método.
Ejemplo parecido: `herramientas.append("resumir")` -> la lista pasa a tener 4 elementos.

### 3. `primero` y `ultimo`
Saca el primer y el último elemento de `modelos` con índices. Concepto: *Índices*. El primero está en la posición 0; para el último usa el índice negativo, así funciona aunque la lista crezca.
Ejemplo parecido: `primera_herramienta = herramientas[0]` y `ultima_herramienta = herramientas[-1]`. Después del paso 2, el último de `modelos` debería ser `"mistral"`.

### 4. El diccionario `config`
Crea un diccionario con tres pares clave: valor. Es la configuración típica que se le pasa a un modelo: qué modelo usar, su temperatura y el máximo de tokens. Concepto: *Diccionarios*. Las claves son textos (con comillas); los números van sin comillas.
Ejemplo parecido: `ajustes = {"idioma": "es", "volumen": 0.8, "pistas": 12}`.

### 5. Añadir `"stream"` a `config`
Añade una clave nueva al diccionario ya creado, en otra línea. `stream` significa que el modelo va enviando la respuesta poco a poco, como cuando ves aparecer el texto en ChatGPT. Concepto: *Añadir y cambiar*. El valor es el booleano verdadero (sin comillas y con mayúscula).
Ejemplo parecido: `ajustes["silencio"] = False`.

### 6. El diccionario `mensaje_usuario`
Un mensaje de chat con dos claves: quién habla y qué dice. Concepto: *Diccionarios* y el formato de la sección *Por qué importa para IA*.
Ejemplo parecido: `respuesta = {"role": "assistant", "content": "¿En qué te ayudo?"}`.

### 7. La lista `conversacion`
Una lista con **dos** elementos, en este orden: un diccionario de sistema escrito directamente, y la variable `mensaje_usuario` (sin comillas, porque es una variable). Concepto: *Colecciones dentro de colecciones*.
Ejemplo parecido: `historial = [{"role": "system", "content": "Habla en inglés"}, respuesta]`.

### 8. `contenido_usuario`
Saca el texto que escribió el usuario **navegando por** `conversacion`: primero eliges la posición de la lista donde está su mensaje y luego la clave del texto. Concepto: *Anidar*, encadenando corchetes de fuera hacia dentro. No vale escribir `"Hola"` a mano ni usar `mensaje_usuario` directamente: el objetivo es practicar el camino.
Ejemplo parecido: con el `historial` de arriba, `historial[0]["content"]` -> `'Habla en inglés'`.

### 9. El conjunto `unicos`
Convierte la lista dada en un conjunto para quitar los repetidos. Concepto: *Tuplas y conjuntos*, función de conversión `set(...)`.
Ejemplo parecido: `set(["x", "y", "x"])` -> `{'x', 'y'}`. En IA sirve, por ejemplo, para quedarte con las herramientas distintas que ha usado un agente.
