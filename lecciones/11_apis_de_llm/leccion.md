# Lección 11 · Hablar con APIs de LLM (HTTP + JSON)

## Por qué importa para IA
Cuando usas ChatGPT, Claude o Llama desde tu programa, el modelo **no está dentro de tu ordenador** (salvo que uses uno local como Ollama). Está en un **servidor** en internet. Tu programa le manda un mensaje y el servidor le contesta. Todo agente, todo cliente MCP y todo chatbot hace esto por debajo, miles de veces.

Las empresas ofrecen librerías oficiales (`openai`, `anthropic`...) que lo hacen por ti, pero solo son un envoltorio de lo que vas a aprender aquí. Si entiendes **qué se envía y qué se recibe**, podrás usar cualquier modelo, depurar errores y no depender de ninguna librería concreta.

## Palabras nuevas
- **API** (*Application Programming Interface*): una «puerta» que un programa ofrece para que **otros programas** le pidan cosas. Una API web es una dirección de internet a la que tu código manda peticiones.
- **LLM** (*Large Language Model*): un modelo de lenguaje grande, como GPT, Claude o Llama.
- **HTTP**: el protocolo (las «normas de conversación») que usan los navegadores y las APIs para hablar con servidores.
- **Petición** (*request*): el mensaje que tú envías al servidor.
- **Respuesta** (*response*): el mensaje que el servidor te devuelve.
- **URL**: la dirección a la que envías la petición, p. ej. `https://api.openai.com/v1/chat/completions`.
- **Endpoint**: una URL concreta de una API que hace una cosa concreta (aquí, «completar un chat»).
- **JSON**: el formato de texto con el que se intercambian los datos (lo viste en la lección 5). Se parece muchísimo a los diccionarios y listas de Python.
- **Payload** o **cuerpo** (*body*): los datos que van dentro de la petición. Aquí, un JSON con el modelo y los mensajes.
- **Cabeceras** (*headers*): datos extra que acompañan a la petición, como la clave de acceso o el tipo de contenido. En Python, un diccionario.
- **Clave de API** (*API key*): una contraseña que identifica tu cuenta y por la que te cobran. **Nunca** la escribas en el código: va en `.env` (lección 5).
- **Bytes**: la forma «cruda» en que viajan los datos por la red. Un texto en Python (`str`) hay que **codificarlo** a bytes para enviarlo, y los bytes recibidos se **decodifican** para volver a tener texto.

## La analogía: enviar una carta certificada
Hablar con una API es como mandar una carta a una oficina:

| Carta | Petición HTTP |
|---|---|
| La dirección del sobre | La URL |
| «Certificada, remitente: cuenta 1234» escrito en el sobre | Las cabeceras (incluida la clave) |
| La carta de dentro | El cuerpo (el JSON con tu pregunta) |
| El método de envío: «entrega esto» | `POST` (método HTTP para enviar datos) |
| La carta de respuesta que te llega | La respuesta (otro JSON) |
| El sello «Devuelto: destinatario desconocido» | El código de estado (200, 401, 404...) |

## La petición, pieza a pieza
Así es una petición a un modelo compatible con OpenAI (el formato que casi todos copian, incluido Ollama):

```
POST https://api.openai.com/v1/chat/completions

Cabeceras:
  Authorization: Bearer sk-TU_CLAVE
  Content-Type: application/json

Cuerpo:
  {"model": "gpt-4o",
   "messages": [{"role": "system", "content": "Eres un asistente breve."},
                {"role": "user", "content": "Hola"}],
   "temperature": 0.7}
```

**Cabeceras:**

- `Authorization: Bearer <clave>`: así demuestras quién eres. *Bearer* significa «el portador de esta clave». Fíjate en que es la palabra `Bearer`, **un espacio**, y la clave.
- `Content-Type: application/json`: le dices al servidor «lo que te mando es JSON».

**Cuerpo (el payload):**

- `"model"`: qué modelo quieres usar, como texto.
- `"messages"`: la conversación, como **lista de diccionarios**. Cada mensaje tiene `"role"` (quién habla) y `"content"` (qué dice).
- `"temperature"`: un número, normalmente entre 0 y 1 (algunas APIs aceptan hasta 2). Cuanto más bajo, respuestas más previsibles; cuanto más alto, más creativas. Por defecto usaremos `0.7`.

### Los roles de los mensajes
El modelo no recuerda nada: **en cada petición le mandas la conversación entera**. Para que sepa quién dijo qué, cada mensaje lleva un rol:

| role | Quién habla | Ejemplo |
|---|---|---|
| `system` | Tú, como programador: instrucciones generales | «Eres un asistente que responde en español y en una frase.» |
| `user` | La persona que usa el programa | «¿Qué es MCP?» |
| `assistant` | El propio modelo (sus respuestas anteriores) | «MCP es un protocolo para conectar herramientas a modelos.» |
| `tool` | El resultado de una herramienta (lección 13) | «{"temperatura": 21}» |

Para seguir una conversación, añades a la lista la respuesta del modelo (como `assistant`) y la nueva pregunta (como `user`), y lo vuelves a mandar todo.

## La respuesta, pieza a pieza
El servidor contesta con un JSON como este (simplificado):

```json
{"id": "chatcmpl-123",
 "choices": [{"index": 0,
              "message": {"role": "assistant", "content": "¡Hola! ¿En qué te ayudo?"}}],
 "usage": {"prompt_tokens": 9, "completion_tokens": 7}}
```

- `"choices"`: una **lista** de posibles respuestas. Casi siempre tiene una sola, en la posición `0`.
- Cada elección tiene un `"message"` con el mismo formato que los que tú mandas (`role` + `content`).
- `"usage"`: cuántos *tokens* (trocitos de palabra) has gastado. Es lo que te cobran.

Para sacar el texto hay que «bajar» por la estructura, igual que en la lección 2:

```python
respuesta = {"choices": [{"message": {"role": "assistant", "content": "¡Hola!"}}]}

respuesta["choices"]                          # -> [{'message': {...}}]     (una lista)
respuesta["choices"][0]                       # -> {'message': {...}}       (su primer elemento, un dict)
respuesta["choices"][0]["message"]            # -> {'role': 'assistant', 'content': '¡Hola!'}
respuesta["choices"][0]["message"]["content"] # -> '¡Hola!'
```

Es decir: *dict → lista → posición 0 → dict → dict → texto*.

### ¿Y si la respuesta viene vacía o rara?
A veces el servidor devuelve un error en lugar de `choices`, o una lista vacía. Si intentas acceder directamente, Python lanza `KeyError` o `IndexError`, que no explican nada. Mejor comprobarlo antes y lanzar tu propio error con un mensaje claro (lección 6):

```python
datos = {"error": "modelo no encontrado"}
datos.get("choices")             # -> None   (.get no falla si la clave no existe)
not datos.get("choices")         # -> True   (None cuenta como "vacío")
not {"choices": []}.get("choices")   # -> True   (una lista vacía también)

if not datos.get("choices"):
    raise ValueError("Respuesta sin choices")
```

`raise ValueError("mensaje")` **lanza** un error a propósito. Quien llamó a tu función puede capturarlo con `try / except ValueError`.

## Del diccionario a los bytes, y vuelta
Por la red no viajan diccionarios de Python, viajan **bytes**. El camino de ida y vuelta es:

```python
import json

payload = {"model": "gpt-4o", "messages": []}

texto = json.dumps(payload)          # dict -> str JSON
print(texto)                         # -> {"model": "gpt-4o", "messages": []}
cuerpo = texto.encode("utf-8")       # str -> bytes
print(cuerpo)                        # -> b'{"model": "gpt-4o", "messages": []}'   (la b'' indica bytes)

# ... se envía, y el servidor responde con bytes ...
bruto = b'{"ok": true}'
json.loads(bruto)                    # -> {'ok': True}   (json.loads acepta bytes directamente)
```

- `json.dumps(objeto)`: de Python a texto JSON (*dump string*).
- `.encode("utf-8")`: de texto a bytes. `utf-8` es la codificación que admite tildes, eñes y emojis.
- `json.loads(texto_o_bytes)`: de JSON a Python (*load string*).

## Enviar la petición de verdad
Con la librería estándar de Python (no hay que instalar nada) se hace así. Esta función **ya viene escrita** en tu ejercicio con el nombre `enviar_real`:

```python
import urllib.request

def enviar_real(url: str, cabeceras: dict, cuerpo: bytes) -> bytes:
    peticion = urllib.request.Request(url, data=cuerpo, headers=cabeceras, method="POST")
    with urllib.request.urlopen(peticion, timeout=30) as respuesta:
        return respuesta.read()          # los bytes que contestó el servidor
```

En proyectos reales se suele usar la librería `httpx`, más cómoda y con versión asíncrona (lección 9):

```python
import httpx

r = httpx.post(url, json=payload, headers=cabeceras, timeout=30)   # json= hace el dumps por ti
r.raise_for_status()        # lanza un error si el código HTTP indica fallo (4xx o 5xx)
datos = r.json()            # bytes -> dict

async with httpx.AsyncClient() as cliente:      # versión async
    r = await cliente.post(url, json=payload, headers=cabeceras)
```

### Códigos de estado HTTP
Cada respuesta trae un número que indica cómo fue:

| Código | Significado | Qué hacer |
|---|---|---|
| 200 | Todo bien | Leer la respuesta |
| 400 | Petición mal formada (JSON incorrecto, falta un campo) | Revisar el payload |
| 401 | No autorizado: clave incorrecta o ausente | Revisar la clave y la cabecera `Authorization` |
| 404 | No encontrado: URL o modelo equivocados | Revisar la URL y el nombre del modelo |
| 429 | Demasiadas peticiones | Esperar un poco y reintentar (*backoff*: cada vez esperar más) |
| 500 | El servidor ha fallado | Reintentar más tarde |

## Inyección de dependencias: el truco para testear sin gastar
Fíjate en la firma de la función que vas a escribir:

```python
def llamar_api(url, payload, api_key, enviar=enviar_real):
```

El último parámetro, `enviar`, es **una función**. En Python las funciones son valores: se pueden pasar como argumento igual que un número (ya lo viste con los decoradores en la lección 8). Por defecto vale `enviar_real`, la que manda la petición de verdad.

¿Para qué? Para que, en los tests, se pueda pasar **una función falsa** que no usa internet y devuelve una respuesta inventada. Así se prueba tu código **sin gastar dinero, sin clave y sin conexión**. Esta técnica se llama **inyección de dependencias**: la función no decide ella misma cómo enviar, sino que «le inyectan» desde fuera la herramienta de envío.

```python
def enviar_de_mentira(url, cabeceras, cuerpo):
    return b'{"choices": [{"message": {"content": "respuesta inventada"}}]}'

def preguntar(pregunta, enviar=enviar_real):
    cuerpo = json.dumps({"q": pregunta}).encode("utf-8")
    return json.loads(enviar("http://ejemplo", {}, cuerpo))     # usa la función RECIBIDA

preguntar("hola", enviar=enviar_de_mentira)
# -> {'choices': [{'message': {'content': 'respuesta inventada'}}]}
```

La clave está en **llamar a `enviar(...)`** (el parámetro), **no** a `enviar_real(...)` directamente. Si llamas a `enviar_real`, el test no podrá sustituirla.

## Probarlo de verdad (opcional)
Si quieres hablar con un modelo real cuando termines:

- OpenAI: crea un `.env` con `OPENAI_API_KEY=...` y usa la URL `https://api.openai.com/v1/chat/completions`.
- Ollama (gratis y local): instala Ollama, ejecuta `ollama pull llama3.2` y usa `http://localhost:11434/v1/chat/completions` (no necesita clave; puedes pasar cualquier texto).

```python
payload = construir_payload("llama3.2", [{"role": "user", "content": "Di hola en una palabra"}])
respuesta = llamar_api("http://localhost:11434/v1/chat/completions", payload, "nada")
print(extraer_texto(respuesta))      # -> Hola   (o algo parecido)
```

## Errores típicos
**1. Bajar por la respuesta cuando no hay `choices`:**

```
KeyError: 'choices'
```

La clave no existe (seguramente el servidor devolvió un error). Comprueba antes con `.get("choices")`.

**2. La lista `choices` está vacía:**

```
IndexError: list index out of range
```

Has pedido la posición `[0]` de una lista vacía.

**3. Enviar texto en vez de bytes** (olvidar `.encode("utf-8")`):

```
TypeError: POST data should be bytes, an iterable of bytes, or a file object. It cannot be of type str.
```

`urllib` solo acepta bytes como cuerpo.

**4. Pasarle a `json.loads` algo que ya es un diccionario:**

```
TypeError: the JSON object must be str, bytes or bytearray, not dict
```

Solo se «decodifica» lo que todavía es texto o bytes.

**5. Clave incorrecta o cabecera mal escrita** (`"Bearer"+clave` sin espacio, o `Authorisation`):

```
urllib.error.HTTPError: HTTP Error 401: Unauthorized
```

**6. Llamar a `enviar_real` en vez de a `enviar`.** En los tests intentará conectarse de verdad a `http://x/api` y fallará con algo como `urllib.error.URLError: <urlopen error [Errno 11001] getaddrinfo failed>` (no encuentra el servidor), o el test dirá que no llamaste a la función recibida.

**7. Devolver el texto en vez del diccionario**, o los bytes sin convertir. Lee bien qué debe devolver cada función.

**8. Escribir la clave de API en el código.** No da error, pero si subes el código a internet, alguien la usará y te llegará la factura. Usa `.env`.

---
## Tu ejercicio, paso a paso
Abre `ejercicio.py`. La función `enviar_real` ya está hecha: **no la toques**. Tienes que completar **tres funciones**.

### Tarea 1 · construir_payload(modelo, mensajes, temperatura=0.7)
**Qué pide:** devolver el diccionario del cuerpo de la petición con tres claves: `"model"`, `"messages"` y `"temperature"`, cada una con el valor del parámetro correspondiente.

- `construir_payload("gpt-4o", [{"role": "user", "content": "Hola"}])` -> `{"model": "gpt-4o", "messages": [{"role": "user", "content": "Hola"}], "temperature": 0.7}`
- `construir_payload("x", msgs, 0.1)["temperature"]` -> `0.1`

**Conceptos:** crear un diccionario (lección 2) y devolverlo. Las claves van **en inglés**, tal cual las espera la API.

**Ejemplo parecido (no es la solución):**

```python
def construir_mensaje(rol: str, texto: str) -> dict:
    return {"role": rol, "content": texto}

construir_mensaje("user", "¿Qué hora es?")   # -> {'role': 'user', 'content': '¿Qué hora es?'}
```

### Tarea 2 · extraer_texto(respuesta)
**Qué pide:** sacar el texto de la respuesta del modelo. Si no hay clave `"choices"` o está vacía, lanzar `ValueError("Respuesta sin choices")`.

- `{"choices": [{"message": {"role": "assistant", "content": "¡Hola!"}}]}` -> `"¡Hola!"`
- `{}` -> lanza `ValueError`
- `{"choices": []}` -> lanza `ValueError`

**Conceptos:** `.get()` + `if not ...` + `raise ValueError(...)`, y luego acceso encadenado `[...][0][...][...]`.

**Ejemplo parecido (no es la solución):**

```python
def primer_tag(articulo: dict) -> str:
    if not articulo.get("tags"):
        raise ValueError("Artículo sin tags")
    return articulo["tags"][0]["nombre"]

primer_tag({"tags": [{"nombre": "ia"}, {"nombre": "python"}]})   # -> 'ia'
primer_tag({"tags": []})                                        # -> ValueError: Artículo sin tags
```

### Tarea 3 · llamar_api(url, payload, api_key, enviar=enviar_real)
**Qué pide:** preparar y enviar la petición usando la función `enviar` que recibes, y devolver la respuesta convertida en diccionario. Son cuatro pasos:

1. Crear el diccionario de cabeceras con `"Authorization"` (la palabra `Bearer`, un espacio y la clave) y `"Content-Type"` (`"application/json"`).
2. Convertir el `payload` a bytes: `json.dumps(...)` y luego `.encode("utf-8")`.
3. Llamar a `enviar(url, cabeceras, cuerpo)`, que devuelve bytes.
4. Convertir esos bytes a diccionario con `json.loads(...)` y devolverlo.

- Con `api_key="SECRETA"`, la cabecera debe ser exactamente `"Bearer SECRETA"`.
- Si `enviar` devuelve `b'{"choices": [{"message": {"content": "ok"}}]}'`, tu función devuelve `{"choices": [{"message": {"content": "ok"}}]}`.

**Conceptos:** f-string para la cabecera, `json.dumps` + `.encode`, llamar a una función recibida como parámetro, `json.loads`.

**Ejemplo parecido (no es la solución):**

```python
def mandar_pedido(url: str, pedido: dict, token: str, transportista=enviar_real) -> dict:
    cabeceras = {"X-Token": token, "Content-Type": "application/json"}
    paquete = json.dumps(pedido).encode("utf-8")
    acuse = transportista(url, cabeceras, paquete)
    return json.loads(acuse)
```

Cuando termines, comprueba tu trabajo con:

```
python aprender.py comprobar 11
```
