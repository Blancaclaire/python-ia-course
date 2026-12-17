import functools

HERRAMIENTAS: dict = {}


def registrar(funcion):
    HERRAMIENTAS[funcion.__name__] = funcion
    return funcion


def herramienta(nombre: str):
    def decorador(funcion):
        HERRAMIENTAS[nombre] = funcion
        return funcion
    return decorador


def contar_llamadas(funcion):
    @functools.wraps(funcion)
    def envoltorio(*args, **kwargs):
        envoltorio.llamadas += 1
        return funcion(*args, **kwargs)

    envoltorio.llamadas = 0
    return envoltorio
