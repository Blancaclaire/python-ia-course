def saludar(nombre: str) -> str:
    """Devuelve "Hola, <nombre>!"."""
    return f"Hola, {nombre}!"


def calcular_coste(tokens: int, precio_por_1k: float = 0.005) -> float:
    """Coste en dólares."""
    return round(tokens / 1000 * precio_por_1k, 6)


def media(*numeros: float) -> float:
    """Media de los números."""
    if not numeros:
        return 0
    return sum(numeros) / len(numeros)


def crear_config(**opciones) -> dict:
    """Configuración por defecto + opciones."""
    return {"model": "gpt-4o", "temperature": 0.7, **opciones}


def dividir_en_trozos(texto: str, tamano: int) -> list[str]:
    """Trocea un texto."""
    return [texto[i:i + tamano] for i in range(0, len(texto), tamano)]
