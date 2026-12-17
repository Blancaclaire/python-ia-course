import json
import urllib.request

# ---------------------------------------------------------------------------
# Lección 11 · Hablar con APIs de LLM (HTTP + JSON)
# enviar_real ya está hecha. Tú completas las tres funciones de debajo,
# sustituyendo cada `...` por tu código.
# ---------------------------------------------------------------------------


def enviar_real(url: str, cabeceras: dict, cuerpo: bytes) -> bytes:
    """(Ya hecha) Envía un POST real. No la toques."""
    peticion = urllib.request.Request(url, data=cuerpo, headers=cabeceras, method="POST")
    with urllib.request.urlopen(peticion, timeout=30) as respuesta:
        return respuesta.read()


# TAREA 1 -------------------------------------------------------------------
def construir_payload(modelo: str, mensajes: list[dict], temperatura: float = 0.7) -> dict:
    """Devuelve el cuerpo (payload) de la petición como diccionario.

    Debe tener exactamente estas tres claves (en inglés, como las pide la API):
      {"model": modelo, "messages": mensajes, "temperature": temperatura}

    Ejemplos:
      construir_payload("gpt-4o", [{"role": "user", "content": "Hola"}])
        ->  {"model": "gpt-4o",
             "messages": [{"role": "user", "content": "Hola"}],
             "temperature": 0.7}                    (0.7 es el valor por defecto)
      construir_payload("x", [], 0.1)["temperature"]   ->  0.1
    """
    ...


# TAREA 2 -------------------------------------------------------------------
def extraer_texto(respuesta: dict) -> str:
    """Saca el texto que ha escrito el modelo de su respuesta.

    El texto está en:  respuesta["choices"][0]["message"]["content"]
    (dict -> lista -> posición 0 -> dict -> dict -> texto)

    Pero ANTES comprueba que hay choices: si respuesta.get("choices") está
    vacío o no existe, lanza:  raise ValueError("Respuesta sin choices")

    Ejemplos:
      extraer_texto({"choices": [{"message": {"role": "assistant", "content": "¡Hola!"}}]})
        ->  "¡Hola!"
      extraer_texto({})                  ->  lanza ValueError
      extraer_texto({"choices": []})     ->  lanza ValueError
    """
    ...


# TAREA 3 -------------------------------------------------------------------
def llamar_api(url: str, payload: dict, api_key: str, enviar=enviar_real) -> dict:
    """Envía `payload` a `url` usando la función `enviar` y devuelve la respuesta como dict.

    Pasos:
      1. Crea las cabeceras:
           {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
         (la palabra Bearer, UN espacio y la clave)
      2. Convierte payload a bytes:  json.dumps(payload).encode("utf-8")
      3. Llama a enviar(url, cabeceras, cuerpo)   <- OJO: la función recibida
         como parámetro (`enviar`), NO enviar_real. Te devuelve bytes.
      4. Convierte esos bytes en dict con json.loads(...) (acepta bytes) y devuélvelo.

    Ejemplo (con una función `enviar` falsa que devuelve
    b'{"choices": [{"message": {"content": "ok"}}]}'):
      llamar_api("http://x/api", {"model": "m", "messages": []}, "SECRETA", enviar=falsa)
        ->  {"choices": [{"message": {"content": "ok"}}]}
      y `falsa` habrá recibido la cabecera "Authorization": "Bearer SECRETA".
    """
    ...
