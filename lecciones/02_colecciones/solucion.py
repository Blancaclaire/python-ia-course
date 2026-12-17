modelos = ["gpt-4o", "claude", "llama3"]
modelos.append("mistral")
primero = modelos[0]
ultimo = modelos[-1]
config = {"model": "gpt-4o", "temperature": 0.2, "max_tokens": 500}
config["stream"] = True
mensaje_usuario = {"role": "user", "content": "Hola"}
conversacion = [{"role": "system", "content": "Eres un asistente"}, mensaje_usuario]
contenido_usuario = conversacion[1]["content"]
unicos = set(["a", "b", "a", "c", "b"])
