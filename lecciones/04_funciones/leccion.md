# Lección 4 · Funciones

## Qué es una función
Una **función** es un trozo de código con nombre que hace una tarea concreta y que puedes usar (llamar) tantas veces como quieras. Ya has usado varias: `print(...)`, `len(...)`, `type(...)`, `set(...)`. Esas vienen con Python; en esta lección aprendes a **crear las tuyas**.

> Analogía: una función es como una máquina de zumo. Le metes algo por arriba (naranjas = los datos de entrada), hace su trabajo por dentro, y te devuelve algo por abajo (zumo = el resultado). No necesitas saber cómo funciona por dentro para usarla: solo qué le metes y qué te devuelve.

¿Para qué sirven?

- **No repetir código**: si haces el mismo cálculo en diez sitios, lo escribes una vez dentro de una función y la llamas diez veces.
- **Ponerle nombre a una tarea**: `calcular_coste(2000)` se entiende mucho mejor que una fórmula suelta.
- **Arreglar en un solo sitio**: si hay un fallo, lo corriges dentro de la función y queda corregido en todos los usos.

## Por qué importa para IA
Una **herramienta** (*tool*) de un agente, o de un servidor MCP, **es una función de Python**. Tú la escribes ("buscar en la base de datos", "consultar el tiempo", "enviar un email") y el modelo de IA **decide cuándo llamarla** y con qué datos. Para que el modelo sepa usarla, lee su nombre, sus parámetros, sus tipos y su descripción. Por eso esta es la lección más importante del curso.

## Definir y llamar una función
**Definir** una función es escribir la receta. **Llamarla** es usarla. Definir no ejecuta nada; solo cuando la llamas se ejecuta su código.

```python
def saludar_cliente(nombre):
    return f"Bienvenido, {nombre}"

mensaje = saludar_cliente("Lucía")   # aquí se LLAMA a la función
print(mensaje)                        # -> Bienvenido, Lucía
print(saludar_cliente("Pablo"))       # -> Bienvenido, Pablo
```

Las piezas, una a una:

- `def` (de *define*) le dice a Python "voy a crear una función".
- `saludar_cliente` es el nombre que tú eliges (mismas reglas que las variables).
- `(nombre)` son los **parámetros**: las "ranuras" por donde entran los datos. Dentro de la función, `nombre` es una variable más.
- `:` al final de la línea, y el **cuerpo** (el código de la función) va debajo con 4 espacios de sangría, como en un `if`.
- `return` **devuelve** un valor: es lo que "sale" de la función y lo que recibe quien la llamó.

**Parámetro** y **argumento** se parecen pero no son lo mismo: el parámetro es el nombre de la ranura en la definición (`nombre`); el argumento es el valor concreto que metes al llamar (`"Lucía"`).
Una función puede tener varios parámetros, separados por comas. Al llamarla, los argumentos se asignan **por orden**:

```python
def area_rectangulo(base, altura):
    return base * altura

area_rectangulo(3, 4)    # -> 12   (base = 3, altura = 4)
```

## return: devolver un resultado
`return` hace dos cosas: **entrega el valor** y **termina la función** en ese mismo momento (lo que haya debajo ya no se ejecuta).

```python
def es_mayor(edad):
    if edad >= 18:
        return True
    return False         # solo se llega aquí si no se cumplió el if

es_mayor(20)    # -> True
es_mayor(15)    # -> False
```

Si una función no tiene `return`, devuelve `None` automáticamente.

### print no es return
Este es el malentendido más común. `print` **muestra** un texto en la pantalla para que lo lea una persona, pero no entrega nada al resto del programa. `return` **entrega** el valor para que el programa lo pueda guardar y usar.

```python
def doble_con_print(n):
    print(n * 2)

def doble_con_return(n):
    return n * 2

a = doble_con_print(5)     # muestra 10 en pantalla...
print(a)                   # -> None   ¡pero a no vale nada!
b = doble_con_return(5)    # no muestra nada...
print(b)                   # -> 10     pero b vale 10 y puedes usarlo
print(b + 1)               # -> 11
```

Los tests del curso (y los agentes de IA) usan lo que tu función **devuelve**, no lo que imprime. Así que en los ejercicios casi siempre necesitas `return`.

## Parámetros con valor por defecto
Puedes darle a un parámetro un **valor por defecto** con `=` en la definición. Si al llamar no le pasas ese argumento, se usa el de por defecto.

```python
def calcular_propina(cuenta, porcentaje=10):
    return cuenta * porcentaje / 100

calcular_propina(50)        # -> 5.0    (porcentaje vale 10, el de por defecto)
calcular_propina(50, 20)    # -> 10.0   (porcentaje vale 20)
```

Los parámetros con valor por defecto van **siempre después** de los que no lo tienen.

## Argumentos con nombre
Al llamar, puedes decir explícitamente a qué parámetro va cada valor, con `nombre=valor`. Así no dependes del orden y el código se lee mejor.

```python
calcular_propina(50, porcentaje=15)           # -> 7.5
calcular_propina(porcentaje=15, cuenta=50)    # -> 7.5  (el orden ya da igual)
```

Las librerías de IA usan esto constantemente: `cliente.chat(model="gpt-4o", temperature=0.2, ...)`.

## Redondear: round
`round(numero, decimales)` redondea un número. Es útil con dinero o con decimales "raros" como `0.30000000000000004`.

```python
round(3.14159, 2)     # -> 3.14
round(0.1 + 0.2, 6)   # -> 0.3
round(2.5678)         # -> 3   (sin decimales -> entero)
```

## Recibir cualquier cantidad de argumentos: `*args`
Si pones un asterisco delante de un parámetro (`*numeros`), la función acepta **cuantos argumentos quieras** (cero, uno, cinco...), y dentro los recibe todos juntos en una **tupla** (lección 2). El nombre habitual es `*args`, pero puedes llamarlo como quieras.

```python
def contar(*cosas):
    return len(cosas)

contar("a", "b", "c")   # -> 3      (cosas = ("a", "b", "c"))
contar()                # -> 0      (cosas = (), una tupla vacía)

def mayor(*numeros):
    return max(numeros)

mayor(4, 9, 2)          # -> 9
```

Funciones de Python útiles con colecciones de números: `sum(...)` suma todos los elementos, `len(...)` cuenta cuántos hay, `max(...)` y `min(...)` dan el mayor y el menor.

```python
sum((4, 9, 2))      # -> 15
len((4, 9, 2))      # -> 3
sum(())             # -> 0
```

Como vimos en la lección 3, una tupla vacía cuenta como "falsa" en un `if`, así que `if not cosas:` significa "si no me han pasado nada". Esto te sirve para evitar errores como dividir entre cero.

## Recibir argumentos con nombre libres: `**kwargs`
Con **dos** asteriscos (`**opciones`), la función acepta cualquier número de **argumentos con nombre**, y dentro los recibe en un **diccionario**. El nombre habitual es `**kwargs` (*keyword arguments*).

```python
def describir(**datos):
    return datos

describir(color="rojo", talla="M")   # -> {'color': 'rojo', 'talla': 'M'}
describir()                          # -> {}
```

Los dos asteriscos también sirven para lo contrario: **desplegar** un diccionario dentro de otro, copiando sus pares. Si una clave se repite, gana la que aparece **más a la derecha**.

```python
base = {"color": "blanco", "talla": "M"}
extra = {"talla": "L", "manga": "corta"}
{**base, **extra}        # -> {'color': 'blanco', 'talla': 'L', 'manga': 'corta'}
{"pais": "ES", **extra}  # -> {'pais': 'ES', 'talla': 'L', 'manga': 'corta'}
```

Esto es justo lo que se hace para "configuración por defecto + lo que pida el usuario".

## Type hints: decir de qué tipo es cada cosa
Un **type hint** (anotación de tipo) es una etiqueta que indica qué tipo de dato espera cada parámetro y qué tipo devuelve la función. Se escribe con `:` después del parámetro y con `->` antes de los dos puntos finales.

```python
def precio_con_iva(precio: float, iva: float = 0.21) -> float:
    return precio * (1 + iva)
```

Se lee: «`precio` es un float, `iva` es un float que por defecto vale 0.21, y la función devuelve un float».
Python **no obliga** a cumplirlos (si pasas un texto no se queja por el hint), pero son **imprescindibles en IA**: las librerías de agentes y de MCP los leen para generar automáticamente la ficha de la herramienta que ve el modelo (lo verás en las lecciones 12 y 14). En los ejercicios **no los borres**: hay un test que lo comprueba.
Tipos que verás a menudo:

| Anotación | Significa |
|---|---|
| `str`, `int`, `float`, `bool` | texto, entero, decimal, verdadero/falso |
| `list[str]` | una lista de textos |
| `dict[str, int]` | un diccionario con claves de texto y valores enteros |
| `dict` | un diccionario cualquiera |

También verás `str | None`: la barra vertical significa "o", así que es "un texto o `None`" (un dato opcional).

## Docstrings: la descripción de la función
Un **docstring** es un texto entre triples comillas `"""..."""` justo en la primera línea del cuerpo. Explica qué hace la función. No hace nada al ejecutarse, pero en IA **es la descripción que lee el modelo** para decidir cuándo usar la herramienta. Escríbelos claros.

```python
def buscar_cliente(email: str) -> dict:
    """Busca un cliente por su email y devuelve sus datos."""
    ...
```

Los `...` (tres puntos, llamados *Ellipsis*) son un "aquí irá código". Una función cuyo cuerpo es solo `...` no hace nada y devuelve `None`. En el ejercicio tendrás que sustituirlos.

## Rebanadas con paso: trocear un texto
Los textos se pueden rebanar igual que las listas (lección 2): `texto[inicio:fin]`. Si el fin se pasa de la longitud, no da error: corta hasta donde haya.

```python
texto = "abcdefghij"
texto[0:4]      # -> 'abcd'
texto[4:8]      # -> 'efgh'
texto[8:12]     # -> 'ij'     (no hay posición 12, pero no falla)
```

Y `range(inicio, fin, paso)` (lección 3) te da los puntos de corte:

```python
list(range(0, 10, 4))   # -> [0, 4, 8]
[texto[i:i + 4] for i in range(0, 10, 4)]   # -> ['abcd', 'efgh', 'ij']
```

Para un texto vacío, `range(0, 0, 4)` no produce ningún número, así que la comprensión da `[]`. Partir documentos en trozos (*chunks*) es el primer paso del **RAG**: la técnica para que un modelo responda usando tus propios documentos.

## Alcance (scope): dónde existe cada variable
Las variables que se crean **dentro** de una función (incluidos sus parámetros) **solo existen dentro** de ella. Desde fuera no se ven. A esto se le llama **alcance** o *scope*.

```python
def calcular():
    resultado = 42
    return resultado

calcular()          # -> 42
print(resultado)    # -> ERROR: NameError: name 'resultado' is not defined
```

Si quieres usar el valor fuera, guarda lo que devuelve: `r = calcular()`.

## Errores típicos

| Mensaje de error | Qué significa | Cómo suele pasar |
|---|---|---|
| `TypeError: saludar() missing 1 required positional argument: 'nombre'` | Llamaste a la función con menos argumentos de los necesarios | `saludar()` sin pasarle el nombre |
| `TypeError: saludar() takes 1 positional argument but 2 were given` | Le pasaste más argumentos de los que acepta | `saludar("Ana", "Luis")` |
| `ZeroDivisionError: division by zero` | Dividiste entre cero | Calcular una media con `len(...)` igual a 0 sin comprobarlo antes |
| `NameError: name 'numeros' is not defined` | Usas una variable que no existe en ese sitio | Escribir mal el nombre del parámetro, o usar fuera una variable de dentro de la función |
| `IndentationError: expected an indented block after function definition` | El cuerpo de la función no tiene sangría | Escribir `return` pegado a la izquierda debajo del `def` |
| `TypeError: unsupported operand type(s) for /: 'str' and 'int'` | Operación entre tipos que no encajan | Pasar un texto donde se esperaba un número |
| `TypeError: 'int' object is not callable` | Pusiste paréntesis detrás de algo que no es una función | Llamaste `sum` a una variable y luego usaste `sum(...)` |

Fallos que no dan error pero hacen fallar los tests:

- **Usar `print` en vez de `return`**: la función "parece" funcionar porque ves el texto, pero devuelve `None`.
- **Dejar los `...`**: la función devuelve `None`. El corrector te dirá que está "sin escribir".
- **Borrar o cambiar los type hints o el nombre de un parámetro**: los tests (y las librerías de IA) dependen de ellos.
- **Olvidar el `round` cuando se pide**: `0.1 + 0.2` no es exactamente `0.3`.
- **Poner el `return` dentro de un bucle** sin querer: la función termina en la primera vuelta.
- **En la mezcla de diccionarios, poner el `**` antes de los valores por defecto**: ganarían los de por defecto en lugar de los del usuario.

---
## Tu ejercicio, paso a paso
En `ejercicio.py` las funciones ya están **definidas** (nombre, parámetros, type hints y docstring), pero su cuerpo es `...`. Tienes que sustituir cada `...` por el código que hace lo que dice el docstring, terminando con un `return`. No cambies la línea del `def`. Luego: `python aprender.py comprobar 4`.
Para probar a mano, puedes añadir al final del archivo líneas como `print(saludar("Ana"))` y ejecutarlo con `python ejercicio.py`.

### 1. `saludar(nombre)`
Debe **devolver** un texto con el saludo y el nombre recibido, exactamente con el formato del docstring (fíjate en la coma, el espacio y la exclamación final). Conceptos: *return* y *f-strings* (lección 1). Una sola línea basta.
Ejemplo parecido: una función `despedir(nombre)` que devuelva `"Adiós, <nombre>."` sería `return f"Adiós, {nombre}."`. En una herramienta de agente, así se construye el texto que se le devuelve al modelo.

### 2. `calcular_coste(tokens, precio_por_1k=0.005)`
Es la fórmula de la lección 1, pero ahora dentro de una función y usando sus **parámetros**. Además, el docstring pide **redondear a 6 decimales** con `round(..., 6)`. Conceptos: *parámetros con valor por defecto*, *round*. El test la llama con un solo argumento (usa el precio por defecto) y con un argumento con nombre.
Ejemplo parecido: `return round(gramos / 100 * precio_por_100g, 2)`.

### 3. `media(*numeros)`
Recibe cualquier cantidad de números y debe devolver su media (suma dividida entre cuántos hay). Si no recibe ninguno, debe devolver `0`, porque si no estarías dividiendo entre cero. Conceptos: *`*args`*, `sum`, `len`, y el truco de "vacío cuenta como falso" para el caso especial. Necesitarás un `if` con su propio `return` antes del cálculo.
Ejemplo parecido (el mayor, o `None` si no hay nada):

```python
def mayor(*valores):
    if not valores:
        return None
    return max(valores)
```

### 4. `crear_config(**opciones)`
Debe devolver un diccionario con la configuración por defecto (`"model"` y `"temperature"` con los valores del docstring) **combinada** con las opciones recibidas; si una opción repite una clave, gana la opción. Conceptos: *`**kwargs`* y *desplegar un diccionario dentro de otro*. Piensa en qué orden poner los pares para que gane lo que pide el usuario.
Ejemplo parecido: `return {"color": "blanco", "talla": "M", **cambios}`, de modo que `crear_camiseta(talla="L")` daría `{'color': 'blanco', 'talla': 'L'}`. Así combinan las librerías de IA sus ajustes por defecto con los tuyos.

### 5. `dividir_en_trozos(texto, tamano)`
Debe devolver una **lista de textos**, cada uno de `tamano` caracteres como máximo, en orden. El último puede ser más corto, y un texto vacío debe dar una lista vacía. Conceptos: *rebanadas con paso*, `range(inicio, fin, paso)` y *comprensiones* (lección 3). La idea: generar los puntos de corte 0, tamano, 2·tamano... y en cada uno cortar un trozo.
Ejemplo parecido: para sacar las **posiciones** de inicio de cada trozo de 4 en un texto de 10 letras: `list(range(0, 10, 4))` -> `[0, 4, 8]`. Tú, en vez de quedarte con la posición, quédate con el trozo de texto que empieza ahí. Esto es el *chunking* que hace el RAG antes de guardar documentos.

> Recuerda: no borres los type hints (`nombre: str`, `-> str`...). Hay un test que lo comprueba, y en MCP son los que le dicen al modelo qué datos tiene que mandar.
