def ejecutar_agente(modelo, herramientas: dict, pregunta: str, max_pasos: int = 5) -> str:
    mensajes = [{"role": "user", "content": pregunta}]
    for _ in range(max_pasos):
        respuesta = modelo(mensajes)
        if respuesta["tipo"] == "texto":
            return respuesta["contenido"]

        nombre = respuesta["nombre"]
        argumentos = respuesta["argumentos"]
        try:
            resultado = herramientas[nombre](**argumentos)
        except Exception as e:
            resultado = f"error: {e}"
        mensajes.append({"role": "assistant", "content": f"[llamada] {nombre} {argumentos}"})
        mensajes.append({"role": "tool", "name": nombre, "content": str(resultado)})
    raise RuntimeError("Se superó el máximo de pasos")
