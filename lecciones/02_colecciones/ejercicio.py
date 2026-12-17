# Escribe tu código en lugar de cada `None` / `...`
#
# RECUERDA
# - Lista:       [elemento1, elemento2, ...]        -> se accede por posición: lista[0]
# - Diccionario: {"clave": valor, "otra": valor}    -> se accede por clave: d["clave"]
# - Las posiciones (índices) empiezan en 0, y -1 es el último.
# - Cuando acabes: python aprender.py comprobar 2

# 1. Lista `modelos` con tres textos: "gpt-4o", "claude", "llama3"
#    Tipo esperado: list de str. Corchetes, comillas en cada texto y comas.
#    Ejemplo parecido: herramientas = ["buscar", "calcular", "traducir"]
modelos = ["gpt-4o", "claude","llama3"]

# 2. Añade "mistral" al final de la lista (en una línea nueva, con .append)
#    No escribas "modelos = ...": .append cambia la lista directamente.
#    Ejemplo parecido: herramientas.append("resumir")
modelos.append("mistral")

# 3. `primero` y `ultimo`: el primer y el último elemento de `modelos`
#    Tipo esperado: str en los dos. Usa índices: el primero es la posición 0
#    y el último se puede pedir con un índice negativo.
#    Debería quedar primero = "gpt-4o" y ultimo = "mistral".
#    Ejemplo parecido: primera = herramientas[0]
primero = modelos[0]
ultimo = modelos[-1]

# 4. Diccionario `config` con "model": "gpt-4o", "temperature": 0.2, "max_tokens": 500
#    Tipo esperado: dict. Llaves {}, dos puntos entre clave y valor, comas entre pares.
#    Los números (0.2 y 500) van sin comillas.
#    Ejemplo parecido: ajustes = {"idioma": "es", "volumen": 0.8}
config = {"model": "gpt-4o", "temperature":0.2, "max_tokens": 500}

# 5. Añade a `config` la clave "stream" con valor True (en una línea nueva)
#    Se hace como d["clave"] = valor. True sin comillas y con T mayúscula.
#    Ejemplo parecido: ajustes["silencio"] = False

config["stream"] = True
# 6. Diccionario `mensaje_usuario` con "role": "user" y "content": "Hola"
#    Tipo esperado: dict con dos claves de texto. Es un mensaje de chat:
#    "role" = quién habla, "content" = lo que dice.
#    Ejemplo parecido: respuesta = {"role": "assistant", "content": "¿En qué te ayudo?"}
mensaje_usuario = {"role":"user", "content":"Hola"}

# 7. Lista `conversacion` con DOS elementos: primero un dict
#    {"role": "system", "content": "Eres un asistente"} y luego `mensaje_usuario`
#    Tipo esperado: list de dicts. `mensaje_usuario` es una variable: va sin comillas.
#    Ejemplo parecido: historial = [{"role": "system", "content": "Habla en inglés"}, respuesta]
conversacion = [{"role": "system", "content": "Eres un asistente"}, mensaje_usuario]

# 8. `contenido_usuario`: el texto del mensaje del usuario, sacándolo de
#    `conversacion` (lista -> posición -> clave)
#    Tipo esperado: str (debe valer "Hola"). Encadena dos corchetes:
#    primero la posición en la lista y después la clave del diccionario.
#    Ejemplo parecido: historial[0]["content"]  -> "Habla en inglés"
contenido_usuario = conversacion[1]["content"]

# 9. `unicos`: conjunto (set) a partir de la lista ["a", "b", "a", "c", "b"]
#    Tipo esperado: set. Convertir una lista con set(...) elimina repetidos.
#    Ejemplo parecido: set(["x", "y", "x"])  -> {"x", "y"}
unicos = set(["a", "b", "a", "c", "b"])
