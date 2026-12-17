import json
import urllib.request


def enviar_real(url: str, cabeceras: dict, cuerpo: bytes) -> bytes:
    peticion = urllib.request.Request(url, data=cuerpo, headers=cabeceras, method="POST")
    with urllib.request.urlopen(peticion, timeout=30) as respuesta:
        return respuesta.read()


def construir_payload(modelo: str, mensajes: list[dict], temperatura: float = 0.7) -> dict:
    return {"model": modelo, "messages": mensajes, "temperature": temperatura}


def extraer_texto(respuesta: dict) -> str:
    if not respuesta.get("choices"):
        raise ValueError("Respuesta sin choices")
    return respuesta["choices"][0]["message"]["content"]


def llamar_api(url: str, payload: dict, api_key: str, enviar=enviar_real) -> dict:
    cabeceras = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    cuerpo = json.dumps(payload).encode("utf-8")
    return json.loads(enviar(url, cabeceras, cuerpo))
