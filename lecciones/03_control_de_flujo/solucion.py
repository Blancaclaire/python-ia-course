palabras = ["hola", "agente", "mcp"]
mensajes = [
    {"contenido": "Hola", "tokens": 5},
    {"contenido": "Resumen de un documento muy largo", "tokens": 450},
    {"contenido": "Gracias", "tokens": 8},
    {"contenido": "Otro texto extenso con detalles", "tokens": 120},
]
temperatura = 1.2

pares = []
for n in range(21):
    if n % 2 == 0:
        pares.append(n)

longitudes = [len(p) for p in palabras]

total_tokens = 0
for m in mensajes:
    total_tokens += m["tokens"]

largos = [m["contenido"] for m in mensajes if m["tokens"] > 100]

if temperatura > 1:
    etiqueta = "creativo"
elif temperatura > 0.5:
    etiqueta = "equilibrado"
else:
    etiqueta = "preciso"

espera = 1
intentos = 0
while espera < 100:
    espera *= 2
    intentos += 1
