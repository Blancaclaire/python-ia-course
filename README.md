# Academia Python para IA

Curso interactivo desde cero (sin saber nada de Python) para crear **herramientas de IA,
agentes, servidores y clientes MCP y conexiones a bases de datos**. Solo se enseña el
Python que necesitas para eso, y **tú escribes el código**: cada lección tiene teoría,
un ejercicio con huecos y un corrector automático.

## Puesta en marcha (una vez)
```powershell
cd aprende-python-ia
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
(Las lecciones 1-13 funcionan sin instalar nada; 14-15 necesitan `mcp`.)

## Versión web (más visual)
```powershell
.venv\Scripts\python web.py        # abre http://127.0.0.1:8765
```
Barra de progreso, teoría con código coloreado, editor y corrector con ✅/❌ en la misma
pantalla. Comparte ejercicios y progreso con la versión de terminal. Solo escucha en tu máquina.

## Cómo estudiar cada lección (terminal)
```powershell
python aprender.py                 # lista + progreso
python aprender.py leer 1          # teoría (o abre lecciones\01_*\leccion.md en VS Code)
# edita lecciones\01_variables_y_tipos\ejercicio.py
python aprender.py comprobar 1     # el corrector te dice qué falla y por qué
python aprender.py pista 1         # pistas progresivas
python aprender.py solucion 1      # solo si estás atascado de verdad
```
Consejo: abre el intérprete (`python`) y prueba cada ejemplo de la teoría tú mismo.
Teclea el código, no lo copies: ahí se aprende.

## Temario
| # | Tema | Para qué lo usarás |
|---|------|--------------------|
| 1 | Variables, tipos, f-strings | Prompts y configuración |
| 2 | Listas y diccionarios | Mensajes y JSON |
| 3 | if / for / while / comprensiones | Procesar datos y reintentos |
| 4 | Funciones y type hints | Una herramienta ES una función |
| 5 | Ficheros, JSON, `.env`, módulos, venv | Claves API, persistencia |
| 6 | Excepciones | Agentes robustos |
| 7 | Clases y dataclasses | Modelar mensajes/configs |
| 8 | Decoradores | Entender `@mcp.tool()` |
| 9 | async / await | SDK de MCP y llamadas a red |
| 10 | SQL con sqlite3 | Bases de datos (vale para PostgreSQL) |
| 11 | APIs de LLM (HTTP+JSON) | Hablar con modelos |
| 12 | Tools y esquemas JSON | Function calling |
| 13 | Bucle de agente | Construir un agente |
| 14 | Servidor MCP | Exponer tus herramientas |
| 15 | Cliente MCP | Conectar con servidores externos |
| 16 | Proyecto final | Unirlo todo por tu cuenta |
