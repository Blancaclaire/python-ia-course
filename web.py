"""Versión web de la Academia: python web.py  ->  http://127.0.0.1:8765

Solo usa la librería estándar. Escucha únicamente en tu máquina (127.0.0.1).
Comparte los ejercicios y el progreso con la versión de terminal (aprender.py).
"""
import json
import subprocess
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import aprender

RAIZ = Path(__file__).parent
PUERTO = 8765
HOSTS_VALIDOS = {f"127.0.0.1:{PUERTO}", f"localhost:{PUERTO}"}


def lanzar(*args: str, timeout: int = 60) -> str:
    try:
        r = subprocess.run(
            [sys.executable, str(RAIZ / "aprender.py"), *args],
            capture_output=True, text=True, encoding="utf-8", timeout=timeout, cwd=RAIZ,
        )
        if "--json" in args and r.stdout.strip():
            return r.stdout.strip()
        return (r.stdout + r.stderr).strip()
    except subprocess.TimeoutExpired:
        return "[ERROR] Tu código tardó más de 60 s (¿bucle infinito?)."


def lecciones() -> list[dict]:
    progreso = aprender.leer_progreso()
    return [
        {
            "n": int(c.name[:2]),
            "titulo": aprender.titulo(c),
            "completada": int(c.name[:2]) in progreso["completadas"],
            "ejercicio": (c / "tests.py").exists(),
        }
        for c in aprender.carpetas()
    ]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def _enviar(self, codigo: int, cuerpo: bytes, tipo: str) -> None:
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def _json(self, datos, codigo: int = 200) -> None:
        self._enviar(codigo, json.dumps(datos, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def _host_ok(self) -> bool:
        if self.headers.get("Host") in HOSTS_VALIDOS:
            return True
        self._json({"error": "host no permitido"}, 403)
        return False

    def do_GET(self):
        if not self._host_ok():
            return
        ruta = self.path.split("?")[0]
        if ruta == "/":
            self._enviar(200, (RAIZ / "web" / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif ruta == "/api/lecciones":
            self._json(lecciones())
        elif ruta.startswith("/api/leccion/"):
            carpeta = aprender.buscar(int(ruta.rsplit("/", 1)[1]))
            ejercicio = carpeta / "ejercicio.py"
            self._json({
                "md": (carpeta / "leccion.md").read_text(encoding="utf-8"),
                "codigo": ejercicio.read_text(encoding="utf-8") if ejercicio.exists() else None,
                "solucion": (carpeta / "solucion.py").exists(),
            })
        elif ruta.startswith("/api/solucion/"):
            carpeta = aprender.buscar(int(ruta.rsplit("/", 1)[1]))
            self._json({"codigo": (carpeta / "solucion.py").read_text(encoding="utf-8")})
        else:
            self._json({"error": "no encontrado"}, 404)

    def do_POST(self):
        if not self._host_ok():
            return
        partes = self.path.strip("/").split("/")  # api/<accion>/<n>
        n = int(partes[2])
        largo = int(self.headers.get("Content-Length", 0))
        datos = json.loads(self.rfile.read(largo) or b"{}")
        carpeta = aprender.buscar(n)
        if partes[1] == "guardar":
            (carpeta / "ejercicio.py").write_text(datos["codigo"], encoding="utf-8", newline="\n")
            self._json({"ok": True})
        elif partes[1] == "comprobar":
            (carpeta / "ejercicio.py").write_text(datos["codigo"], encoding="utf-8", newline="\n")
            salida = lanzar("comprobar", str(n), "--json")
            try:
                res = json.loads(salida)
            except ValueError:
                res = {"fallo_interno": salida}
            self._json(res)
        elif partes[1] == "pista":
            self._json({"salida": lanzar("pista", str(n))})
        else:
            self._json({"error": "no encontrado"}, 404)


def main() -> None:
    servidor = ThreadingHTTPServer(("127.0.0.1", PUERTO), Handler)
    url = f"http://127.0.0.1:{PUERTO}"
    print(f"Academia web en {url}  (Ctrl+C para parar)")
    webbrowser.open(url)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nHasta luego.")


if __name__ == "__main__":
    main()
