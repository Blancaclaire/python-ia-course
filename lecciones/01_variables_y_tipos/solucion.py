modelo = "gpt-4o"
temperatura = 0.7
max_tokens = 1000
mensaje = f"Usando {modelo} con temperatura {temperatura}"
coste = max_tokens / 1000 * 0.005
es_creativo = temperatura > 0.5
titulo = "  agente de ventas  ".strip().upper()
