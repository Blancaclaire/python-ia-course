PISTAS = [
    "registrar: solo son dos líneas. Primero apunta la función en el registro con su nombre como clave: HERRAMIENTAS[funcion.__name__] = funcion. Luego return funcion (¡sin paréntesis!)",
    "herramienta (idea): necesitas una función DENTRO de herramienta. herramienta recibe el nombre; la de dentro (def decorador(funcion):) recibe la función. Al final de herramienta: return decorador",
    "herramienta (código): dentro de decorador escribe HERRAMIENTAS[nombre] = funcion y return funcion. Ojo: la clave es `nombre` (el texto del paréntesis), no funcion.__name__",
    "contar_llamadas (idea): dentro define def envoltorio(*args, **kwargs): con @functools.wraps(funcion) en la línea de encima. El envoltorio suma 1 a envoltorio.llamadas y hace return funcion(*args, **kwargs)",
    "contar_llamadas (final): después del def envoltorio (con la sangría de contar_llamadas, no la del envoltorio) escribe envoltorio.llamadas = 0 y luego return envoltorio",
]


def test_registrar(ej):
    ej.HERRAMIENTAS.clear()

    @ej.registrar
    def sumar(a, b):
        return a + b

    assert "sumar" in ej.HERRAMIENTAS, f"HERRAMIENTAS = {ej.HERRAMIENTAS!r}"
    assert sumar(1, 2) == 3, "el decorador debe devolver la función original"
    assert ej.HERRAMIENTAS["sumar"](2, 2) == 4


def test_herramienta_con_parametros(ej):
    ej.HERRAMIENTAS.clear()

    @ej.herramienta("suma_numeros")
    def sumar(a, b):
        return a + b

    assert list(ej.HERRAMIENTAS) == ["suma_numeros"], f"HERRAMIENTAS = {ej.HERRAMIENTAS!r}"
    assert sumar(2, 3) == 5


def test_contar_llamadas(ej):
    @ej.contar_llamadas
    def doble(x, extra=0):
        """Dobla."""
        return x * 2 + extra

    assert doble.llamadas == 0
    assert doble(2) == 4
    assert doble(3, extra=1) == 7
    assert doble.llamadas == 2, f"llamadas = {doble.llamadas}"
    assert doble.__name__ == "doble" and doble.__doc__ == "Dobla.", "falta @functools.wraps(funcion)"
