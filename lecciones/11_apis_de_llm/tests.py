import json

PISTAS = [
    "construir_payload: solo tienes que devolver un diccionario con tres claves en inglés: return {\"model\": modelo, \"messages\": mensajes, \"temperature\": temperatura}",
    "extraer_texto (idea): primero comprueba con `if not respuesta.get(\"choices\"):` (vale para cuando no existe y para cuando es []) y en ese caso raise ValueError(\"Respuesta sin choices\"). Si no, baja por la estructura paso a paso.",
    "extraer_texto (código): return respuesta[\"choices\"][0][\"message\"][\"content\"]",
    "llamar_api (pasos 1 y 2): cabeceras = {\"Authorization\": f\"Bearer {api_key}\", \"Content-Type\": \"application/json\"}; cuerpo = json.dumps(payload).encode(\"utf-8\")",
    "llamar_api (pasos 3 y 4): bruto = enviar(url, cabeceras, cuerpo)  (la función del parámetro, no enviar_real); return json.loads(bruto)",
]


def test_construir_payload(ej):
    msgs = [{"role": "user", "content": "Hola"}]
    assert ej.construir_payload("gpt-4o", msgs) == {"model": "gpt-4o", "messages": msgs, "temperature": 0.7}
    assert ej.construir_payload("x", msgs, 0.1)["temperature"] == 0.1


def test_extraer_texto(ej):
    resp = {"choices": [{"message": {"role": "assistant", "content": "¡Hola!"}}]}
    assert ej.extraer_texto(resp) == "¡Hola!"


def test_extraer_texto_error(ej):
    for mala in ({}, {"choices": []}):
        try:
            ej.extraer_texto(mala)
        except ValueError:
            continue
        raise AssertionError(f"debía lanzar ValueError con {mala!r}")


def test_llamar_api(ej):
    recibido = {}

    def enviar_falso(url, cabeceras, cuerpo):
        recibido.update(url=url, cabeceras=cabeceras, cuerpo=cuerpo)
        return json.dumps({"choices": [{"message": {"content": "ok"}}]}).encode("utf-8")

    payload = {"model": "m", "messages": []}
    r = ej.llamar_api("http://x/api", payload, "SECRETA", enviar=enviar_falso)
    assert recibido, "no llamaste a la función `enviar` que recibes como parámetro"
    assert recibido["url"] == "http://x/api"
    assert recibido["cabeceras"]["Authorization"] == "Bearer SECRETA"
    assert recibido["cabeceras"]["Content-Type"] == "application/json"
    assert isinstance(recibido["cuerpo"], bytes) and json.loads(recibido["cuerpo"]) == payload
    assert r == {"choices": [{"message": {"content": "ok"}}]}, f"devolvió {r!r}"
