# Datos de partida (no los toques)
#   palabras: lista de textos.
#   mensajes: lista de diccionarios; cada uno tiene "contenido" (texto) y "tokens" (entero).
#   temperatura: un decimal.
palabras = ["hola", "agente", "mcp"]
mensajes = [
    {"contenido": "Hola", "tokens": 5},
    {"contenido": "Resumen de un documento muy largo", "tokens": 450},
    {"contenido": "Gracias", "tokens": 8},
    {"contenido": "Otro texto extenso con detalles", "tokens": 120},
]
temperatura = 1.2

# RECUERDA: las líneas que van "dentro" de un for / if / while llevan
# dos puntos (:) al final de la línea de arriba y 4 espacios de sangría.
# Cuando acabes: python aprender.py comprobar 3

# 1. `pares`: lista con los pares de 0 a 20 (ambos incluidos).
#    Hazlo con un for + if (o con range(0, 21, 2) si lo prefieres) y .append
#    Tipo esperado: list de int -> [0, 2, 4, ..., 20]
#    Escribe el bucle DEBAJO de `pares = []` (no borres esa línea).
#    Ojo: range(n) llega hasta n-1. Un número es par si n % 2 == 0.
#    Ejemplo parecido (múltiplos de 5 hasta 30):
#        for n in range(31):
#            if n % 5 == 0:
#                multiplos.append(n)
pares = []


# 2. `longitudes`: con una comprensión de lista, la longitud (len) de cada palabra
#    Tipo esperado: list de int -> una longitud por cada palabra de `palabras`.
#    Forma: [lo_que_quiero for elemento in coleccion]
#    Ejemplo parecido: [x.upper() for x in ["sí", "no"]]  -> ["SÍ", "NO"]
longitudes = None

# 3. `total_tokens`: suma de los "tokens" de todos los `mensajes` (for + acumulador)
#    Tipo esperado: int (debe dar 583).
#    Escribe el for DEBAJO de `total_tokens = 0`; en cada vuelta suma m["tokens"].
#    Ejemplo parecido:
#        for p in pedidos:
#            total_euros += p["total"]
total_tokens = 0


# 4. `largos`: lista con el "contenido" de los mensajes con más de 100 tokens
#    (comprensión con if)
#    Tipo esperado: list de str (los textos, no los diccionarios enteros).
#    Forma: [lo_que_quiero for elemento in coleccion if condicion]
#    Ejemplo parecido: [p["cliente"] for p in pedidos if p["total"] > 40]
largos = None

# 5. `etiqueta`: "creativo" si temperatura > 1, "equilibrado" si > 0.5, si no "preciso"
#    Tipo esperado: str. Sustituye la línea de abajo por un if / elif / else
#    con una asignación `etiqueta = "..."` (con sangría) en cada rama.
#    Pon primero la condición más exigente (> 1).
#    Ejemplo parecido:
#        if velocidad > 120:
#            aviso = "multa"
#        elif velocidad > 90:
#            aviso = "precaución"
#        else:
#            aviso = "ok"
etiqueta = None


# 6. Backoff: empieza con espera = 1 e intentos = 0. Mientras espera < 100,
#    duplica espera y suma 1 a intentos.
#    Resultado esperado: espera = 128 e intentos = 7.
#    Escribe el while DEBAJO de estas dos líneas. Duplicar: x *= 2; sumar 1: x += 1
#    Ejemplo parecido:
#        while nivel < 50:
#            nivel *= 3
#            pasos += 1
espera = 1
intentos = 0

