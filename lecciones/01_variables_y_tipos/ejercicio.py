# Sustituye cada `None` por tu código. Escribe las líneas tú mismo.
#
# CÓMO LEER ESTE ARCHIVO
# - Las líneas que empiezan por # son comentarios: Python las ignora.
#   Aquí te explican qué escribir en la línea de código que va justo debajo.
# - Cada tarea crea UNA variable: a la izquierda del = va el nombre (ya escrito)
#   y a la derecha, el valor que tienes que poner tú.
# - Cuando acabes: python aprender.py comprobar 1

# 1. Variable `modelo` con el texto "gpt-4o"
#    Tipo esperado: str (texto) -> va ENTRE COMILLAS.
#    Ejemplo parecido: asistente = "claude"
modelo = "gpt-4o"

# 2. Variable `temperatura` con el decimal 0.7
#    Tipo esperado: float (decimal) -> SIN comillas y con PUNTO, no coma.
#    Ejemplo parecido: precio = 2.5
temperatura = 0.7

# 3. Variable `max_tokens` con el entero 1000
#    Tipo esperado: int (número entero) -> sin comillas y sin decimales.
#    Ejemplo parecido: intentos_maximos = 3
max_tokens = 1000

# 4. `mensaje`: un f-string que valga exactamente
#    "Usando gpt-4o con temperatura 0.7"  (usa las variables, no copies el texto)
#    Tipo esperado: str. Una f-string lleva una f antes de las comillas y
#    las variables entre llaves {}. Cuida los espacios: debe coincidir exacto.
#    Ejemplo parecido: informe = f"Hoy en {ciudad} hay {grados} grados"
mensaje = (f"Usando {modelo} con temperatura {temperatura}")

# 5. `coste`: tokens/1000 * 0.005 dólares por cada 1000 tokens (usa max_tokens)
#    Tipo esperado: float. Escribe la cuenta con la variable, no el resultado.
#    Debe dar 0.005 (1000 tokens = 1 paquete de mil, a 0.005 el paquete).
#    Ejemplo parecido: coste_queso = gramos / 100 * 1.5
coste = (max_tokens)/1000 * 0.005

# 6. `es_creativo`: True si la temperatura es mayor que 0.5 (una comparación)
#    Tipo esperado: bool (True o False). No escribas True a mano:
#    escribe la comparación con > y Python calculará el resultado.
#    Ejemplo parecido: es_caro = precio > 100
es_creativo = (temperatura) > 0.5

# 7. `titulo`: el texto "  agente de ventas  " sin espacios a los lados
#    y en mayúsculas. Pista: encadena dos métodos de str.
#    Tipo esperado: str. Debe quedar "AGENTE DE VENTAS".
#    En Python el método que quita espacios de los extremos es .strip()
#    (¡.trim() no existe en Python!) y el que pasa a mayúsculas es .upper()
#    Ejemplo parecido: "  hola mundo  ".strip().lower()  -> "hola mundo"
titulo = "  agente de ventas  ".strip().upper()
