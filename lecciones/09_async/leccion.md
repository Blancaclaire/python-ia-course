# Lección 9 · async / await

## Por qué importa para IA
Hasta ahora todo tu código hacía las cosas **una detrás de otra**, y cada línea terminaba casi al instante. Pero cuando trabajas con IA, gran parte del tiempo tu programa no está calculando nada: está **esperando**.

- Esperando a que un modelo de lenguaje (LLM) conteste por internet (1, 5, 20 segundos...).
- Esperando a que una base de datos devuelva unas filas.
- Esperando a que un servidor MCP responda a una petición.

Mientras esperas, el ordenador está parado sin hacer nada útil. La programación **asíncrona** (`async`) es la forma de aprovechar ese tiempo muerto: mientras una tarea espera, otra puede avanzar. Así puedes, por ejemplo, preguntar a 5 modelos a la vez y tardar lo mismo que preguntando a uno.

Además hay un motivo práctico: **el SDK oficial de MCP es asíncrono**. Si no entiendes `async` y `await`, no podrás escribir ni servidores ni clientes MCP (lecciones 14 y 15). Por eso esta lección es imprescindible.

> Palabras nuevas: **síncrono** = una cosa detrás de otra, esperando a que cada una termine. **Asíncrono** = puedo empezar algo, dejarlo esperando y mientras tanto hacer otra cosa.

## La analogía del camarero
Imagina un restaurante con **un solo camarero**.

**Camarero síncrono (el malo):** toma el pedido de la mesa 1, va a la cocina y se queda **plantado delante del cocinero** hasta que el plato está listo (10 minutos). Lo lleva a la mesa 1. Solo entonces va a la mesa 2. Con 5 mesas, la última espera 50 minutos.

**Camarero asíncrono (el bueno):** toma el pedido de la mesa 1, lo deja en cocina y, **mientras se cocina**, va a la mesa 2, luego a la 3... Cuando un plato está listo, lo recoge y lo lleva. Con 5 mesas, todas comen más o menos a los 10 minutos.

Fíjate en algo importante: **sigue habiendo un solo camarero**. No trabaja más rápido ni hay más personal. Simplemente **no pierde el tiempo esperando de pie**. Eso es exactamente `async`:

| Restaurante | Python |
|---|---|
| El camarero | El *bucle de eventos* (event loop), que reparte el trabajo |
| Cada mesa | Una *tarea* o *corrutina* |
| «Dejo el pedido en cocina y me voy» | `await` algo que tarda (la red, un `sleep`...) |
| La cocina preparando el plato | La red / la base de datos / el modelo trabajando |
| Atender varias mesas a la vez | `asyncio.gather(...)` |
| «Si en 15 min no sale el plato, lo cancelo» | `asyncio.wait_for(..., timeout=...)` |

## Palabras nuevas de esta lección
- **`asyncio`**: módulo que viene con Python para programar de forma asíncrona. Hay que importarlo: `import asyncio`.
- **Función asíncrona**: una función definida con `async def` en vez de `def`.
- **Corrutina** (*coroutine*): lo que obtienes cuando **llamas** a una función `async`. Es como un «pedido apuntado pero todavía no servido»: aún no se ha ejecutado.
- **`await`**: palabra que significa «espera aquí el resultado de esto; mientras tanto, que otros avancen». Es el momento en que el camarero deja el pedido en cocina y se va a otra mesa.
- **Bucle de eventos** (*event loop*): el «camarero». Es el motor que decide qué tarea avanza en cada momento. Lo arranca `asyncio.run(...)`.
- **Concurrencia**: varias tareas *en marcha* al mismo tiempo (aunque solo una se esté ejecutando en cada instante).
- **Timeout**: tiempo máximo de espera. Si se supera, se abandona.

## Tu primera función asíncrona
Compara una función normal con una asíncrona:

```python
import time
import asyncio

def pedir_lento(nombre: str) -> str:          # función NORMAL
    time.sleep(1)                             # bloquea: el programa entero se para 1 s
    return f"dato:{nombre}"

async def pedir(nombre: str) -> str:          # función ASÍNCRONA (async def)
    await asyncio.sleep(1)                    # espera 1 s SIN bloquear a los demás
    return f"dato:{nombre}"
```

`asyncio.sleep(segundos)` es la versión asíncrona de `time.sleep`. En los ejercicios la usamos para **simular** una espera de red (como si llamáramos a un modelo de verdad).

Ahora, ¿cómo se ejecuta `pedir`? **No basta con llamarla**:

```python
c = pedir("a")
print(c)          # -> <coroutine object pedir at 0x...>   ¡no es "dato:a"!
```

Llamar a una función `async` solo **crea la corrutina** (el pedido apuntado). Para que se ejecute y obtener su resultado tienes que **esperarla con `await`**, y `await` solo se puede escribir **dentro** de otra función `async def`:

```python
async def main():
    resultado = await pedir("a")      # ahora sí se ejecuta
    print(resultado)                  # -> dato:a

asyncio.run(main())                   # arranca el bucle de eventos y ejecuta main()
```

`asyncio.run(...)` es el **puente** entre el mundo normal y el mundo async: recibe una corrutina, enciende el «camarero», la ejecuta hasta el final y te devuelve su resultado.

### Las 3 reglas de oro
1. `await` solo se puede usar **dentro de `async def`**.
2. Llamar a una función async **sin `await`** no la ejecuta: solo devuelve una corrutina.
3. `asyncio.run(...)` se usa **una sola vez**, en el nivel más alto de tu programa, para arrancarlo todo.

> En los ejercicios de este curso **no necesitas escribir `asyncio.run`**: el comprobador ya se encarga de ejecutar tus funciones async.

## Varias cosas a la vez: asyncio.gather
Si haces `await` uno detrás de otro, sigues esperando en fila (camarero malo):

```python
async def main():
    a = await pedir("a")      # 1 s
    b = await pedir("b")      # otro 1 s
    c = await pedir("c")      # otro 1 s
    print([a, b, c])          # -> ['dato:a', 'dato:b', 'dato:c']   (tardó ~3 s)
```

`asyncio.gather(...)` recibe **varias corrutinas**, las pone en marcha **todas a la vez** y espera a que terminen todas:

```python
async def main():
    resultados = await asyncio.gather(pedir("a"), pedir("b"), pedir("c"))
    print(resultados)         # -> ['dato:a', 'dato:b', 'dato:c']   (tardó ~1 s)
```

Dos detalles importantes:

- Los resultados vuelven **en el mismo orden** en que pasaste las corrutinas, aunque alguna termine antes.
- Hay que hacer `await` al `gather` (es otra cosa que «se espera»).

### Con una lista de nombres: el asterisco `*`
Normalmente no sabes de antemano cuántas tareas habrá: tienes una **lista**. Puedes crear una lista de corrutinas con una *list comprehension* (lección 3):

```python
nombres = ["a", "b", "c"]
corrutinas = [pedir(n) for n in nombres]     # lista con 3 corrutinas (aún no ejecutadas)
```

Pero `gather` no quiere **una lista**, quiere las corrutinas **sueltas**, separadas por comas. El asterisco `*` delante de una lista la **desempaqueta**: convierte `[x, y, z]` en `x, y, z` como argumentos.

```python
def tres(a, b, c):
    return a + b + c

numeros = [1, 2, 3]
tres(*numeros)        # -> 6    (es lo mismo que tres(1, 2, 3))

resultados = await asyncio.gather(*corrutinas)    # igual que gather(c1, c2, c3)
```

### ¿Lista o no lista?
`gather` devuelve los resultados en una lista. Si quieres asegurarte al 100 % de que tienes una `list` normal (algunos tests lo comprueban), envuélvelo en `list(...)`:

```python
resultados = list(await asyncio.gather(*corrutinas))
type(resultados)      # -> <class 'list'>
```

## Esperar como máximo X segundos: asyncio.wait_for
Los servicios de red a veces se cuelgan. Un agente no puede quedarse esperando para siempre. `asyncio.wait_for(corrutina, timeout=segundos)` espera la corrutina, pero si tarda más de lo indicado, **la cancela y lanza la excepción `asyncio.TimeoutError`** (en Python moderno es lo mismo que `TimeoutError`).

Como es una excepción, se captura con `try / except` (lección 6):

```python
async def main():
    try:
        r = await asyncio.wait_for(pedir("a"), timeout=0.5)   # pedir tarda 1 s
    except asyncio.TimeoutError:
        r = "se cansó de esperar"
    print(r)              # -> se cansó de esperar

    r2 = await asyncio.wait_for(pedir("b"), timeout=5)        # le sobra tiempo
    print(r2)             # -> dato:b
```

El segundo argumento se puede pasar con nombre (`timeout=0.5`) o sin nombre (`wait_for(corrutina, 0.5)`): es lo mismo.

Fíjate en que `wait_for` recibe una **corrutina** (algo sin ejecutar todavía), no un resultado. Por eso escribimos `pedir("a")` sin `await` delante: el `await` lo ponemos al `wait_for`.

## Pasar corrutinas como argumento
Una corrutina es un valor más: se puede guardar en una variable o pasar a otra función, que será quien la espere.

```python
async def esperar_y_avisar(corrutina):
    resultado = await corrutina          # aquí se ejecuta de verdad
    return f"Listo: {resultado}"

# dentro de otra función async:
await esperar_y_avisar(pedir("z"))       # -> 'Listo: dato:z'
```

Esto lo usarás en el ejercicio 3: recibes una corrutina «cerrada» y decides cómo esperarla.

## async with y async for (para más adelante)
Algunos objetos necesitan abrirse y cerrarse de forma asíncrona (una conexión a un servidor MCP, a una base de datos remota...). Para eso existe `async with`, que es igual que el `with` de los ficheros (lección 5) pero con `await` por dentro:

```python
async with cliente_mcp(...) as sesion:      # abre la conexión (esperando)
    resultado = await sesion.llamar(...)     # la usa
# al salir del bloque, la conexión se cierra sola
```

Lo verás de verdad en la lección 15. De momento basta con reconocerlo.

## Errores típicos
**1. Olvidar el `await`.** Escribes `r = pedir("a")` dentro de una función async. No da error en esa línea, pero `r` es una corrutina, no el texto. Y al final Python avisa:

```
RuntimeWarning: coroutine 'pedir' was never awaited
```

Significa: «creaste un pedido y nadie lo sirvió nunca». Solución: `r = await pedir("a")`.

**2. Usar `await` fuera de `async def`.**

```
SyntaxError: 'await' outside async function
```

Significa que la función donde escribiste `await` es un `def` normal. Solución: cámbiala a `async def`.

**3. Olvidar poner `async` a la función.** Si escribes `def obtener_dato(...)` con un `await` dentro, verás el error anterior. Si no tiene `await` pero el test hace `await ej.obtener_dato(...)`, verás:

```
TypeError: object str can't be used in 'await' expression
```

Significa: «me pides esperar algo que no es esperable (un simple texto)».

**4. Usar `time.sleep` en vez de `asyncio.sleep`.** No da error, pero **bloquea a todo el mundo**: es el camarero plantado en la cocina. Tu `gather` tardará la suma de todas las esperas y el test de velocidad fallará.

**5. Pasar la lista a `gather` sin asterisco.**

```
TypeError: unhashable type: 'list'
```

Significa que `gather` recibió una lista entera en vez de corrutinas sueltas. Solución: `asyncio.gather(*lista)`.

**6. Hacer `await` en fila cuando querías paralelo.** Un `for` con `await` dentro de cada vuelta funciona, pero tarda la suma de todas las esperas. Si quieres velocidad, usa `gather`.

**7. No capturar el timeout.** Si no pones `try / except asyncio.TimeoutError`, el programa se detiene con `TimeoutError` en lugar de devolver tu valor de reserva.

**8. Llamar a `asyncio.run` dentro de algo que ya es async.**

```
RuntimeError: asyncio.run() cannot be called from a running event loop
```

Significa que el «camarero» ya estaba trabajando. Dentro de una función async, usa `await`, no `asyncio.run`.

---
## Tu ejercicio, paso a paso
Abre `ejercicio.py`. Tienes que completar **tres funciones**, y las tres son `async def` (ya vienen así; no les quites el `async`). Sustituye cada `...` por tu código.

### Tarea 1 · obtener_dato(nombre, espera=0.1)
**Qué pide:** simular que pides un dato por la red. La función debe **esperar** `espera` segundos sin bloquear y luego **devolver** el texto `"dato:"` seguido del nombre.

- Entrada: `obtener_dato("x", 0)` -> Salida: `"dato:x"`
- Entrada: `obtener_dato("hola")` -> espera 0.1 s -> Salida: `"dato:hola"`

**Conceptos:** `await asyncio.sleep(...)` y un *f-string* (lección 1).

**Ejemplo parecido (no es la solución):**

```python
async def saludar_tarde(persona: str, segundos: float = 2) -> str:
    await asyncio.sleep(segundos)
    return f"hola,{persona}"
```

### Tarea 2 · obtener_todos(nombres)
**Qué pide:** recibir una lista de nombres y pedir el dato de **todos a la vez**, usando tu `obtener_dato` (con su espera por defecto, es decir, pasándole solo el nombre). Devuelve una **lista** con los resultados en el mismo orden.

- Entrada: `["a", "b", "c"]` -> Salida: `["dato:a", "dato:b", "dato:c"]`
- El test mide el tiempo: con 5 nombres debe tardar ~0.1 s, no 0.5 s. Si va en fila, falla.

**Conceptos:** *list comprehension* para crear las corrutinas, `asyncio.gather(*...)` para lanzarlas a la vez, `await` al gather y `list(...)` para asegurarte de devolver una lista.

**Ejemplo parecido (no es la solución):**

```python
async def saludar_a_todos(personas: list[str]) -> list[str]:
    tareas = [saludar_tarde(p, 1) for p in personas]
    return list(await asyncio.gather(*tareas))
```

### Tarea 3 · con_timeout(corrutina, segundos)
**Qué pide:** recibes una corrutina **ya creada** (sin ejecutar) y un número de segundos. Espérala como máximo esos segundos. Si termina a tiempo, devuelve su resultado; si tarda más, devuelve `None`.

- `con_timeout(obtener_dato("x", 0.01), 1)` -> `"dato:x"` (le sobra tiempo)
- `con_timeout(obtener_dato("x", 1), 0.05)` -> `None` (tarda 1 s y solo le damos 0.05)

**Conceptos:** `asyncio.wait_for(...)` dentro de un `try`, y `except asyncio.TimeoutError:` para devolver `None`. Ojo: la corrutina ya te llega creada, así que **no** pongas paréntesis detrás de `corrutina`.

**Ejemplo parecido (no es la solución):**

```python
async def con_plan_b(tarea, limite: float):
    try:
        return await asyncio.wait_for(tarea, limite)
    except asyncio.TimeoutError:
        return "plan B"
```

Cuando termines, comprueba tu trabajo con:

```
python aprender.py comprobar 9
```
