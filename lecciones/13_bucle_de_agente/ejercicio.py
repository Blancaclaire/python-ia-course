def ejecutar_agente(modelo, herramientas: dict, pregunta: str, max_pasos: int = 5) -> str:
    """Bucle de agente: pregunta al modelo, ejecuta las herramientas que pida
    y repite hasta que el modelo dé una respuesta de texto.

    PARÁMETROS (te los dan los tests, tú no los creas):
    - `modelo`: una FUNCIÓN. Se llama así: `modelo(mensajes)`. Devuelve un dict
      con una de estas dos formas:
          {"tipo": "texto", "contenido": "El resultado es 5"}                    <- respuesta final
          {"tipo": "herramienta", "nombre": "sumar", "argumentos": {"a": 2, "b": 3}}  <- pide una tool
    - `herramientas`: un dict {nombre: función}, por ejemplo {"sumar": lambda a, b: a + b}.
    - `pregunta`: el texto del usuario, por ejemplo "¿2+3?".
    - `max_pasos`: cuántas veces como mucho se llama al modelo (por defecto 5).

    DEVUELVE: el texto final del modelo (un str), por ejemplo "El resultado es 5".

    ALGORITMO (cada tarea está explicada en "Tu ejercicio, paso a paso" de la lección):

      TAREA 1. Crea la lista del historial con el mensaje del usuario:
               mensajes = [{"role": "user", "content": pregunta}]

      TAREA 2. Repite como mucho `max_pasos` veces (usa `for _ in range(max_pasos):`).
               Las tareas 3 a 6 van DENTRO del bucle.

      TAREA 3. Llama al modelo con la lista: respuesta = modelo(mensajes)

      TAREA 4. Si respuesta["tipo"] == "texto":  devuelve (return) respuesta["contenido"].

      TAREA 5. Si no, el modelo quiere una herramienta:
               - lee nombre = respuesta["nombre"] y argumentos = respuesta["argumentos"]
               - dentro de un try, busca la función en `herramientas` por su nombre y
                 llámala con **argumentos  (equivale a sumar(a=2, b=3)).
               - si falla (el nombre no existe -> KeyError, o la función lanza una
                 excepción), atrápalo con `except Exception as e` y usa como resultado
                 el texto f"error: {e}".  ¡El agente NO debe morir!
                 Ejemplo: herramienta que lanza ValueError("boom") -> resultado "error: boom"

      TAREA 6. Después del try/except (pase lo que pase), añade a `mensajes`, en este orden:
               {"role": "assistant", "content": f"[llamada] {nombre} {argumentos}"}
               {"role": "tool", "name": nombre, "content": str(resultado)}   <- content SIEMPRE str
               Ejemplo: tras sumar(a=2, b=3) el último mensaje es
               {"role": "tool", "name": "sumar", "content": "5"}

      TAREA 7. FUERA del bucle (misma sangría que el `for`): si se llega aquí es que se
               agotaron los pasos sin respuesta final. Lanza:
               raise RuntimeError("Se superó el máximo de pasos")

    EJEMPLOS DE USO:
      ejecutar_agente(modelo_calculadora, {"sumar": lambda a, b: a + b}, "¿2+3?")
      # -> "El resultado es 5"
      ejecutar_agente(lambda m: {"tipo": "texto", "contenido": "hola"}, {}, "x")
      # -> "hola"   (respuesta directa, sin herramientas)
    """
    # Borra el `...` de abajo y escribe aquí tu código (tareas 1 a 7).
    ...
