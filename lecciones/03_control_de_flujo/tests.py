PISTAS = [
    "Los bloques de for/if/while terminan su primera línea en : y las de dentro llevan 4 espacios. Escribe los bucles debajo de las variables que ya están creadas (pares = [], total_tokens = 0, espera = 1...).",
    "pares: range(21) da 0..20; dentro del for, un if con n % 2 == 0 y pares.append(n). Longitudes: [len(p) for p in palabras]",
    "total_tokens: for m in mensajes: y dentro total_tokens += m[\"tokens\"]",
    "largos: comprensión que guarda m[\"contenido\"] y filtra por m[\"tokens\"] > 100: [m[\"contenido\"] for m in mensajes if m[\"tokens\"] > 100]",
    "etiqueta: if temperatura > 1: etiqueta = \"creativo\" / elif temperatura > 0.5: etiqueta = \"equilibrado\" / else: etiqueta = \"preciso\" (cada asignación en su línea con sangría)",
    "Backoff: while espera < 100: y dentro, en dos líneas con sangría, espera *= 2 e intentos += 1",
]


def test_pares(ej):
    assert ej.pares == list(range(0, 21, 2)), f"pares = {ej.pares!r}"


def test_longitudes(ej):
    assert ej.longitudes == [4, 6, 3], f"longitudes = {ej.longitudes!r}"


def test_total_tokens(ej):
    assert ej.total_tokens == 583, f"total_tokens = {ej.total_tokens!r}"


def test_largos(ej):
    assert ej.largos == ["Resumen de un documento muy largo", "Otro texto extenso con detalles"], f"largos = {ej.largos!r}"


def test_etiqueta(ej):
    assert ej.etiqueta == "creativo", f"etiqueta = {ej.etiqueta!r}"


def test_backoff(ej):
    assert ej.espera == 128 and ej.intentos == 7, f"espera={ej.espera!r}, intentos={ej.intentos!r} (esperado 128 y 7)"
