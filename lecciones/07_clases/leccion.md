# Lección 7 · Clases y dataclasses

Hasta ahora has guardado datos en variables, listas y diccionarios, y has escrito funciones que trabajan con ellos. Pero los datos y las funciones estaban separados. Una **clase** te permite juntar en un mismo «paquete» unos datos y las acciones que tienen sentido con esos datos. En esta lección aprenderás a crear tus propias clases, a usar las **dataclasses** (clases pensadas para guardar datos con muy poco código) y a combinar objetos entre sí.

## Por qué importa para IA

Una conversación con un modelo de IA es una lista de mensajes, y cada mensaje tiene un rol (`"system"`, `"user"`, `"assistant"`) y un contenido. Podrías manejarlo todo con dicts sueltos, pero enseguida se vuelve un lío. Con clases puedes tener:

- Un `Mensaje` que sabe convertirse en el dict que espera la API.
- Una `Conversacion` que guarda los mensajes, sabe añadir uno nuevo y sabe contar cuánto texto lleva.
- Una `ConfigModelo` con el modelo, la temperatura y las herramientas, con valores por defecto sensatos.

Además, todas las librerías de IA que usarás (OpenAI, Anthropic, MCP, Pydantic) están llenas de clases. Cuando escribas `cliente = OpenAI()` o `servidor = FastMCP("demo")` estarás creando objetos de una clase. Si entiendes las clases, entiendes qué estás haciendo.

## Vocabulario de la lección

| Palabra | Qué significa |
|---|---|
| clase | Un **molde** o plano que describe cómo es un tipo de cosa: qué datos tiene y qué sabe hacer. Por convenio su nombre empieza por mayúscula: `Mensaje`. |
| objeto (o instancia) | Una cosa concreta creada a partir de una clase. De la clase `Mensaje` puedes crear mil mensajes distintos. |
| instanciar | Crear un objeto a partir de la clase. Se hace «llamando» a la clase como si fuera una función: `Mensaje(...)`. |
| atributo | Un dato guardado dentro de un objeto. Se lee con un punto: `mensaje.role`. |
| método | Una función definida dentro de una clase. Se llama con un punto: `conversacion.anadir(...)`. |
| `self` | Dentro de un método, «este objeto en concreto», el objeto con el que se llamó al método. |
| `__init__` | Método especial que Python ejecuta automáticamente al crear un objeto, para prepararlo. |
| dataclass | Una clase a la que Python le escribe automáticamente el `__init__` y otras cosas, a partir de una lista de campos. |
| campo (*field*) | En una dataclass, cada uno de los datos declarados: `role: str`. |
| decorador | Una línea que empieza por `@` encima de una clase o función y le añade comportamiento. Aquí usarás `@dataclass`; en la lección 8 verás cómo funcionan por dentro. |

## Clase y objeto: el molde y las galletas

*Analogía:* una clase es un molde de galletas; los objetos son las galletas. Con un solo molde haces muchas galletas; todas tienen la misma forma, pero cada una puede llevar un glaseado distinto (sus datos).

Ya has usado clases sin saberlo: `str`, `list` y `dict` son clases. `"hola"` es un objeto de la clase `str`, y `.upper()` es uno de sus métodos.

```python
type("hola")        # -> <class 'str'>
type([1, 2])        # -> <class 'list'>
"hola".upper()      # -> 'HOLA'    (método de los objetos str)
```

## Tu primera clase

```python
class Perro:
    def __init__(self, nombre, edad):
        self.nombre = nombre        # atributo
        self.edad = edad            # atributo

    def ladrar(self):               # método
        return f"{self.nombre} dice: ¡guau!"

    def cumplir_anios(self):        # método que cambia un atributo
        self.edad = self.edad + 1
```

Ahora vamos a usarla, línea a línea:

```python
toby = Perro("Toby", 3)     # crea un objeto: Python llama a __init__(toby, "Toby", 3)
luna = Perro("Luna", 7)     # otro objeto distinto, con sus propios datos

toby.nombre                 # -> 'Toby'
luna.nombre                 # -> 'Luna'
toby.ladrar()               # -> 'Toby dice: ¡guau!'
toby.cumplir_anios()
toby.edad                   # -> 4
luna.edad                   # -> 7     (a Luna no le ha pasado nada)
```

Fíjate en estas reglas:

- Los métodos se escriben **dentro** de la clase, con sangría, usando `def` igual que una función normal.
- El **primer parámetro** de todo método es `self`. Al llamar, **no** lo pasas tú: `toby.ladrar()` se convierte por dentro en `Perro.ladrar(toby)`. Python mete el objeto que está antes del punto como `self`.
- `self.nombre = nombre` significa «guarda en **este** objeto un atributo llamado `nombre` con el valor que me pasaron». Sin el `self.` delante, sería una variable normal que desaparece al terminar el método.
- `__init__` (dos guiones bajos a cada lado; se lee «init», de *initialize*, inicializar) se ejecuta solo al crear el objeto. Los argumentos que pongas en `Perro("Toby", 3)` llegan a `__init__` después de `self`.

*Analogía para `self`:* en un formulario pone «Yo, ____, declaro...». Cada persona que lo rellena pone su propio nombre. `self` es ese hueco: cada objeto se pone a sí mismo.

### Un atributo puede ser una lista (u otros objetos)

```python
class ListaCompra:
    def __init__(self, tienda):
        self.tienda = tienda
        self.productos = []                  # cada objeto empieza con su lista vacía

    def anadir(self, producto):
        self.productos.append(producto)      # modifica la lista de ESTE objeto

    def cuantos(self):
        return len(self.productos)

lista = ListaCompra("Mercadona")
lista.anadir("pan")
lista.anadir("leche")
lista.productos                              # -> ['pan', 'leche']
lista.cuantos()                              # -> 2
```

Un objeto también puede guardar **otros objetos**. Por ejemplo, una `Perrera` podría tener `self.perros = [Perro("Toby", 3)]`, y luego un método que recorra `self.perros` y use `perro.nombre` de cada uno. Esa es exactamente la relación entre `Conversacion` y `Mensaje` en tu ejercicio.

## dataclass: clases para guardar datos, con mucho menos código

Muchas clases solo sirven para **agrupar datos**. Escribir el `__init__` con un `self.x = x` por cada dato es repetitivo. Las **dataclasses** lo hacen por ti:

```python
from dataclasses import dataclass

@dataclass
class Punto:
    x: int
    y: int
```

Eso es todo. Al poner `@dataclass` encima de la clase y listar los campos con la forma `nombre: tipo`, Python genera automáticamente un `__init__` equivalente a:

```python
def __init__(self, x, y):
    self.x = x
    self.y = y
```

Y además genera una forma legible de imprimirlo y de comparar:

```python
p = Punto(3, 4)          # en el mismo orden en que declaraste los campos
p.x                      # -> 3
print(p)                 # -> Punto(x=3, y=4)
Punto(3, 4) == Punto(3, 4)   # -> True
q = Punto(y=1, x=2)      # también por nombre
q                        # -> Punto(x=2, y=1)
```

Sin `@dataclass`, `print(p)` mostraría algo poco útil como `<__main__.Punto object at 0x000001...>` y dos puntos iguales no serían `==`.

`x: int` es una **anotación de tipo**: indica qué tipo de dato se espera. En una dataclass es obligatoria, porque es lo que le dice a Python «esto es un campo».

### Métodos en una dataclass

Una dataclass es una clase normal, así que puedes añadirle métodos debajo de los campos, igual que antes:

```python
@dataclass
class Producto:
    nombre: str
    precio: float

    def con_iva(self) -> float:
        return round(self.precio * 1.21, 2)

    def a_texto(self) -> str:
        return f"{self.nombre}: {self.precio} €"

pan = Producto("pan", 1.0)
pan.con_iva()        # -> 1.21
pan.a_texto()        # -> 'pan: 1.0 €'
```

### Valores por defecto

Puedes dar un valor por defecto a un campo con `=`. Si al crear el objeto no lo indicas, se usa ese valor:

```python
@dataclass
class Usuario:
    nombre: str = "anónimo"
    idioma: str = "es"

Usuario()                   # -> Usuario(nombre='anónimo', idioma='es')
Usuario("Ana")              # -> Usuario(nombre='Ana', idioma='es')
Usuario(idioma="en")        # -> Usuario(nombre='anónimo', idioma='en')
```

Regla: los campos **sin** valor por defecto tienen que ir **antes** que los que sí lo tienen (igual que en los parámetros de una función).

### La trampa de las listas por defecto: `field(default_factory=list)`

Si un campo debe empezar como lista vacía, **no** puedes escribir `= []`. Python no te deja:

```python
@dataclass
class Mochila:
    cosas: list = []
# ValueError: mutable default <class 'list'> for field cosas is not allowed: use default_factory
```

¿Por qué? Porque ese `[]` se crearía **una sola vez** y lo **compartirían todos** los objetos: si metes algo en la mochila de Ana, aparecería también en la de Luis. Una lista es *mutable* (se puede modificar), y compartirla sería un desastre.

La solución es decirle «cada vez que crees un objeto, fabrica una lista nueva»:

```python
from dataclasses import dataclass, field

@dataclass
class Mochila:
    dueno: str
    cosas: list[str] = field(default_factory=list)

a = Mochila("Ana")
b = Mochila("Luis")
a.cosas.append("libro")
a.cosas            # -> ['libro']
b.cosas            # -> []      (cada uno tiene su propia lista)
```

- `field(...)` permite configurar un campo con más detalle.
- `default_factory=list` significa «para el valor por defecto, llama a `list()`», que fabrica una lista vacía nueva cada vez. Ojo: se escribe `list`, **sin** paréntesis (le pasas la función, no su resultado).
- `list[str]` es la anotación «lista de textos».

*Analogía:* `= []` sería una única mochila colgada en la puerta del colegio que usan todos los alumnos. `default_factory=list` es una fábrica que le da a cada alumno su mochila nueva.

### `asdict`: de dataclass a diccionario

`asdict` convierte una dataclass en un dict, con todos sus campos. Muy útil para luego pasarlo a JSON:

```python
from dataclasses import asdict

asdict(Mochila("Ana"))      # -> {'dueno': 'Ana', 'cosas': []}
```

## Recorrer objetos: listas por comprensión y `sum`

Ya conoces el bucle `for` para recorrer una lista. Con objetos lo usarás constantemente: «para cada objeto de la lista, coge este atributo» o «llama a este método».

```python
perros = [Perro("Toby", 3), Perro("Luna", 7)]

nombres = []
for p in perros:
    nombres.append(p.nombre)
nombres                                  # -> ['Toby', 'Luna']
```

Lo mismo en una sola línea, con una **lista por comprensión** (una forma compacta de crear una lista a partir de otra):

```python
[p.nombre for p in perros]               # -> ['Toby', 'Luna']
[p.ladrar() for p in perros]             # -> ['Toby dice: ¡guau!', 'Luna dice: ¡guau!']
```

Y para **sumar** algo de cada objeto, `sum` acepta esa misma forma sin los corchetes:

```python
sum(p.edad for p in perros)              # -> 10
sum(len(p.nombre) for p in perros)       # -> 8    (4 letras de Toby + 4 de Luna)
```

## Pydantic (adelanto)

`pydantic` es una librería muy usada en IA. Su `BaseModel` es como una dataclass que además **valida** los datos (si dices que `edad` es `int` y te pasan `"hola"`, da error) y convierte fácilmente entre JSON y objetos:

```python
from pydantic import BaseModel

class Persona(BaseModel):
    nombre: str
    edad: int

Persona(nombre="Ana", edad="30")     # -> Persona(nombre='Ana', edad=30)  (convierte "30" en 30)
```

MCP y las APIs de modelos lo usan para describir los argumentos de las herramientas y para pedir «salidas estructuradas» (que el modelo responda con un JSON con una forma concreta). Lo verás más adelante; la sintaxis te resultará familiar porque es casi igual que la de una dataclass.

## Herencia (muy breve)

Una clase puede **heredar** de otra: recibe todo lo que tiene la clase «madre» y puede añadir o cambiar cosas. Se escribe la madre entre paréntesis:

```python
class ErrorDeHerramienta(Exception):
    pass

raise ErrorDeHerramienta("no se encontró el fichero")
# ErrorDeHerramienta: no se encontró el fichero
```

Este es el uso más común que verás: crear tus propios tipos de error heredando de `Exception` (lección 6). `pass` significa «no hago nada más»: la clase hereda todo y ya está.

## Errores típicos

| Mensaje de Python | Qué significa y cómo arreglarlo |
|---|---|
| `TypeError: Mensaje() takes no arguments` | Creas el objeto con argumentos, pero la clase no tiene `__init__`. Probablemente olvidaste poner `@dataclass` encima de la clase o declarar los campos. |
| `TypeError: Mensaje.__init__() missing 1 required positional argument: 'content'` | Al crear el objeto te faltó un dato obligatorio. Cuenta cuántos campos sin valor por defecto tiene la clase. |
| `TypeError: Conversacion.anadir() takes 2 positional arguments but 3 were given` | Olvidaste poner `self` como primer parámetro del método. Python siempre le pasa el objeto como primer argumento. |
| `AttributeError: 'Conversacion' object has no attribute 'mensajes'` | Escribiste `mensajes = [...]` en vez de `self.mensajes = [...]` en `__init__`, así que el objeto no guardó nada. |
| `NameError: name 'mensajes' is not defined` | Dentro de un método usaste `mensajes` a secas. Los atributos se usan siempre con `self.` delante. |
| `ValueError: mutable default <class 'list'> for field herramientas is not allowed: use default_factory` | Escribiste `= []` en un campo de dataclass. Usa `field(default_factory=list)`. |
| `TypeError: non-default argument 'b' follows default argument` | En la dataclass pusiste un campo sin valor por defecto después de uno que sí lo tiene. Reordénalos. |
| `AttributeError: 'dict' object has no attribute 'content'` | Tratas un dict como si fuera un objeto. A un dict se accede con `d["content"]`; a un objeto, con `obj.content`. |

Otros despistes frecuentes:

- Llamar a un método sin paréntesis: `c.a_lista` devuelve el método en sí, no la lista. Hace falta `c.a_lista()`.
- Escribir `field(default_factory=list())` con paréntesis: le pasas una lista, no la «fábrica».
- Guardar en `self.mensajes` dicts en vez de objetos `Mensaje` (o al revés) y luego no poder usar `.a_dict()` o `.content`.
- Olvidar el `return` en un método que debe devolver algo: devuelve `None`.

## Tu ejercicio, paso a paso

Abre `ejercicio.py`. Aquí no rellenas `...` en funciones sueltas, sino que **completas clases**. Comprueba con:

`python aprender.py comprobar 7`

### Tarea 1 · `Mensaje` como dataclass

**Qué pide:** la clase `Mensaje` ya existe pero está incompleta. Tienes que:

1. Poner `@dataclass` en la línea justo encima de `class Mensaje:`.
2. Declarar dos campos, al principio del cuerpo de la clase: `role` (texto) y `content` (texto), en ese orden.
3. Escribir el método `a_dict`, que devuelva un dict con las claves `"role"` y `"content"` y los valores de este objeto.

Así, `Mensaje("user", "Hola")` creará un objeto y `.a_dict()` devolverá `{"role": "user", "content": "Hola"}`, que es justo el formato que piden las APIs de chat.

**Conceptos:** decorador `@dataclass`, campos con anotación de tipo, método con `self`.

**Ejemplo parecido:** una dataclass `Contacto` con un método que la convierte en texto:

```python
@dataclass
class Contacto:
    nombre: str
    telefono: str

    def a_texto(self) -> str:
        return f"{self.nombre} ({self.telefono})"

Contacto("Ana", "600111222").a_texto()   # -> 'Ana (600111222)'
```

Tú, en vez de un texto, devuelves un **dict**, y tus campos se llaman `role` y `content`.

### Tarea 2 · `ConfigModelo` como dataclass con valores por defecto

**Qué pide:** convertir `ConfigModelo` en una dataclass con tres campos, todos con valor por defecto:

| Campo | Tipo | Valor por defecto |
|---|---|---|
| `modelo` | `str` | `"gpt-4o"` |
| `temperatura` | `float` | `0.7` |
| `herramientas` | `list[str]` | una lista vacía **nueva** para cada objeto |

Así `ConfigModelo()` dará `modelo="gpt-4o"`, `temperatura=0.7`, `herramientas=[]`, y `ConfigModelo(temperatura=0.1)` cambiará solo la temperatura. Borra el `pass` cuando pongas los campos.

**Conceptos:** valores por defecto en dataclass y `field(default_factory=list)`. La comprobación verifica que dos configuraciones **no** comparten la misma lista.

**Ejemplo parecido:** la `Mochila` de arriba, o esta:

```python
@dataclass
class Partida:
    jugador: str = "anónimo"
    vidas: int = 3
    objetos: list[str] = field(default_factory=list)

Partida()           # -> Partida(jugador='anónimo', vidas=3, objetos=[])
Partida(vidas=5)    # -> Partida(jugador='anónimo', vidas=5, objetos=[])
```

### Tarea 3 · `Conversacion`, una clase normal que contiene `Mensaje`s

**Qué pide:** escribir a mano (sin `@dataclass`) una clase con cuatro métodos. Borra el `pass` y escribe:

1. `__init__(self, sistema)`: guarda en `self.mensajes` una lista que ya empieza con **un** mensaje: un `Mensaje` con rol `"system"` y contenido `sistema`.
2. `anadir(self, role, content)`: crea un `Mensaje` nuevo con esos datos y lo añade al **final** de `self.mensajes`. No devuelve nada.
3. `a_lista(self)`: devuelve una lista con el dict de cada mensaje, en orden (usa el `a_dict()` de la tarea 1 sobre cada mensaje).
4. `total_caracteres(self)`: devuelve la suma de las longitudes (`len`) del `content` de todos los mensajes.

Ejemplo de uso esperado:

```python
c = Conversacion("Eres un asistente")
c.anadir("user", "Hola")
c.a_lista()
# -> [{'role': 'system', 'content': 'Eres un asistente'},
#     {'role': 'user', 'content': 'Hola'}]
c.total_caracteres()      # -> 21   (17 + 4)
```

**Conceptos:** `__init__`, `self.atributo`, métodos, objetos dentro de una lista, lista por comprensión y `sum(...)`.

**Ejemplo parecido:** un `Carrito` que guarda objetos `Producto` (la dataclass de más arriba):

```python
class Carrito:
    def __init__(self, cliente):
        self.cliente = cliente
        self.productos = [Producto("bolsa", 0.1)]      # empieza con una bolsa

    def meter(self, nombre, precio):
        self.productos.append(Producto(nombre, precio))

    def textos(self):
        return [p.a_texto() for p in self.productos]

    def total(self):
        return sum(p.precio for p in self.productos)

carrito = Carrito("Ana")
carrito.meter("pan", 1.0)
carrito.textos()     # -> ['bolsa: 0.1 €', 'pan: 1.0 €']
carrito.total()      # -> 1.1
```

Tu `Conversacion` tiene la misma forma: cambia los productos por mensajes, `a_texto` por `a_dict`, y el precio por la longitud del contenido.

Si te atascas: `python aprender.py pista 7`.
