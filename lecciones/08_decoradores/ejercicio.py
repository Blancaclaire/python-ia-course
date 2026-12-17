"""Lección 8 · Decoradores.

Escribe los 3 decoradores: sustituye cada `...` por tu código.
NO cambies los nombres de las funciones ni el dict HERRAMIENTAS.
Comprueba tu trabajo con:  python aprender.py comprobar 8
"""
import functools   # para @functools.wraps(funcion) en la tarea 3

# El "registro": aquí se irán apuntando las funciones decoradas, por nombre.
HERRAMIENTAS: dict = {}


# ---------------------------------------------------------------------------
# Tarea 1
# ---------------------------------------------------------------------------
def registrar(funcion):
    """Decorador SIN parámetros. Se usa así:   @registrar

    Debe hacer dos cosas:
      1. Guardar la función en el dict HERRAMIENTAS, usando su nombre
         (funcion.__name__) como clave.
      2. Devolver la MISMA función, sin cambios (si no hay `return`, la
         función decorada pasaría a valer None).

    Ejemplo:
        @registrar
        def sumar(a, b):
            return a + b

        HERRAMIENTAS   # -> {"sumar": <la función sumar>}
        sumar(1, 2)    # -> 3
    """
    ...


# ---------------------------------------------------------------------------
# Tarea 2
# ---------------------------------------------------------------------------
def herramienta(nombre: str):
    """Decorador CON parámetro. Se usa así:   @herramienta("suma_numeros")

    Primero se llama a herramienta("suma_numeros"), y lo que DEVUELVE es el
    decorador de verdad, que luego recibe la función. Así que aquí dentro:
      1. Define una función anidada, por ejemplo `def decorador(funcion):`, que
         guarde la función en HERRAMIENTAS[nombre] (la clave es el `nombre` que
         te pasan, NO funcion.__name__) y devuelva la función sin cambios.
      2. Devuelve ese decorador (sin paréntesis: return decorador).

    Ejemplo:
        @herramienta("suma_numeros")
        def sumar(a, b):
            return a + b

        list(HERRAMIENTAS)   # -> ["suma_numeros"]
        sumar(2, 3)          # -> 5
    """
    ...


# ---------------------------------------------------------------------------
# Tarea 3
# ---------------------------------------------------------------------------
def contar_llamadas(funcion):
    """Decorador que ENVUELVE la función para contar cuántas veces se la llama.

    Aquí dentro:
      1. Define una función anidada  `def envoltorio(*args, **kwargs):`  y ponle
         justo encima  @functools.wraps(funcion)  (para conservar el nombre y
         el docstring de la original).
      2. Dentro del envoltorio: suma 1 a  envoltorio.llamadas , llama a la
         original con  funcion(*args, **kwargs)  y devuelve su resultado.
      3. Fuera del envoltorio (después de definirlo): pon  envoltorio.llamadas = 0
         y devuelve el envoltorio.

    Ejemplo:
        @contar_llamadas
        def doble(x, extra=0):
            return x * 2 + extra

        doble.llamadas      # -> 0
        doble(2)            # -> 4
        doble(3, extra=1)   # -> 7
        doble.llamadas      # -> 2
        doble.__name__      # -> "doble"
    """
    ...
