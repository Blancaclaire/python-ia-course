# Escribe el cuerpo de cada función (sustituye los `...`). Cada una tiene su docstring.
#
# CÓMO HACERLO
# - No cambies la línea del `def` (nombre, parámetros y type hints): los tests y,
#   más adelante, las librerías de IA dependen de ella.
# - Sustituye el `...` por tu código, con 4 espacios de sangría.
# - Termina siempre con `return <valor>`. ¡return, no print! Los tests miran
#   lo que la función DEVUELVE.
# - Para probar a mano, añade al final por ejemplo: print(saludar("Ana"))
# - Cuando acabes: python aprender.py comprobar 4


# 1. saludar: devuelve un str. Usa una f-string con el parámetro `nombre`.
#    Ejemplo parecido:
#        def despedir(nombre: str) -> str:
#            return f"Adiós, {nombre}."
def saludar(nombre: str) -> str:
    """Devuelve "Hola, <nombre>!"  (ej: saludar("Ana") -> "Hola, Ana!")."""
    ...


# 2. calcular_coste: devuelve un float. Usa los dos parámetros (no números fijos)
#    y redondea el resultado con round(valor, 6).
#    calcular_coste(2000) -> 0.01   |   calcular_coste(500, precio_por_1k=0.01) -> 0.005
#    Ejemplo parecido: return round(gramos / 100 * precio_por_100g, 2)
def calcular_coste(tokens: int, precio_por_1k: float = 0.005) -> float:
    """Coste = tokens / 1000 * precio_por_1k, redondeado a 6 decimales (round(x, 6))."""
    ...


# 3. media: `numeros` llega como una tupla con todos los argumentos.
#    media(2, 4, 6) -> 4.0   |   media() -> 0
#    Primero trata el caso "no hay números" (un if con su return) y después
#    calcula suma / cantidad con sum(...) y len(...).
#    Ejemplo parecido:
#        def mayor(*valores):
#            if not valores:
#                return None
#            return max(valores)
def media(*numeros: float) -> float:
    """Media de los números recibidos. Si no recibe ninguno, devuelve 0."""
    ...


# 4. crear_config: `opciones` llega como un dict con los argumentos con nombre.
#    Devuelve un dict nuevo con los valores por defecto y, encima, las opciones
#    (si se repite una clave, debe ganar la opción del usuario).
#    Ejemplo parecido: return {"color": "blanco", "talla": "M", **cambios}
def crear_config(**opciones) -> dict:
    """Devuelve {"model": "gpt-4o", "temperature": 0.7} actualizado con `opciones`.
    crear_config(temperature=0.1, stream=True)
      -> {"model": "gpt-4o", "temperature": 0.1, "stream": True}"""
    ...


# 5. dividir_en_trozos: devuelve una list de str.
#    Los puntos de corte son 0, tamano, 2*tamano... -> range(0, len(texto), tamano)
#    y en cada punto cortas, con una rebanada, un trozo de `tamano` caracteres.
#    Texto vacío -> [].
#    Ejemplo parecido (posiciones de inicio, no trozos):
#        list(range(0, 10, 4))  -> [0, 4, 8]
def dividir_en_trozos(texto: str, tamano: int) -> list[str]:
    """Parte `texto` en trozos de `tamano` caracteres (el último puede ser menor).
    dividir_en_trozos("abcdefg", 3) -> ["abc", "def", "g"]
    (Así se preparan documentos para RAG.)"""
    ...
