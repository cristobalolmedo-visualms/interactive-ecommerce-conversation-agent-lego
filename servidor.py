"""Servidor local de la cabeza conversacional.

Sirve la página y hace de intermediario con ElevenLabs para que la clave nunca llegue al navegador.
Uso: (set -a && . ~/Desktop/11labs/.env.local && . ./.env.local && set +a && python3 servidor.py)
  ELEVENLABS_API_KEY  clave de ElevenLabs (en ~/Desktop/11labs/.env.local)
  AGENT_ID            identificador del agente (en ./.env.local, lo escribe agente/crear_agente.py)
"""
import json, os, sys, urllib.error, urllib.parse, urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RAIZ = Path(__file__).parent
API = "https://api.elevenlabs.io"
CLAVE, AGENTE = os.environ.get("ELEVENLABS_API_KEY", ""), os.environ.get("AGENT_ID", "")
PUBLICOS = {"/", "/index.html", "/accesorios.glb", "/tienda.json"}   # solo la página; ni .env.local ni la carpeta agente/ se sirven


def eleven(ruta, metodo="GET", cuerpo=None):
    req = urllib.request.Request(API + ruta, method=metodo, data=json.dumps(cuerpo).encode() if cuerpo else None,
                                 headers={"xi-api-key": CLAVE, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


class Manejador(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(RAIZ), **k)

    def responde(self, codigo, datos):
        b = json.dumps(datos, ensure_ascii=False).encode()
        self.send_response(codigo); self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b)

    def api(self, fn):
        if not CLAVE or not AGENTE:
            return self.responde(500, {"error": "Falta ELEVENLABS_API_KEY o AGENT_ID al arrancar el servidor."})
        try:
            self.responde(200, fn())
        except urllib.error.HTTPError as e:
            try: msg = json.loads(e.read()).get("detail", {}).get("message", "")
            except Exception: msg = ""
            self.responde(502, {"error": f"ElevenLabs respondió {e.code}. {msg}".strip()})
        except Exception as e:
            self.responde(502, {"error": f"No se pudo hablar con ElevenLabs: {type(e).__name__}"})

    def do_GET(self):
        ruta = urllib.parse.urlparse(self.path).path
        if ruta == "/api/sesion":   # dirección firmada de un solo uso para abrir la conversación
            return self.api(lambda: {"signedUrl": eleven(f"/v1/convai/conversation/get-signed-url?agent_id={AGENTE}")["signed_url"]})
        if ruta == "/api/voces":
            def voces():
                actual = eleven(f"/v1/convai/agents/{AGENTE}")["conversation_config"]["tts"]["voice_id"]
                vs = eleven("/v2/voices?page_size=100").get("voices", [])
                def fila(v):
                    l = v.get("labels") or {}
                    es = any((x.get("language") or "").startswith("es") for x in (v.get("verified_languages") or [])) or l.get("language") == "es"
                    return {"id": v["voice_id"], "nombre": v["name"], "categoria": v.get("category"), "genero": l.get("gender"), "espanol": es}
                return {"actual": actual, "voces": sorted(map(fila, vs), key=lambda f: (not f["espanol"], f["nombre"]))}
            return self.api(voces)
        if ruta not in PUBLICOS:
            return self.send_error(404)
        super().do_GET()

    def do_POST(self):
        if urllib.parse.urlparse(self.path).path != "/api/voz":
            return self.send_error(404)
        if self.headers.get("Origin") not in (None, f"http://localhost:{PUERTO}", f"http://127.0.0.1:{PUERTO}"):
            return self.send_error(403)
        datos = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0)) or 0) or b"{}")
        voz = str(datos.get("voz", ""))
        if not voz.isalnum():
            return self.responde(400, {"error": "Voz no válida."})
        # cambia la voz por defecto del agente en ElevenLabs
        self.api(lambda: (eleven(f"/v1/convai/agents/{AGENTE}", "PATCH", {"conversation_config": {"tts": {"voice_id": voz}}}), {"ok": True, "voz": voz})[1])

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.command, urllib.parse.urlparse(self.path).path))   # sin query: no deja rastro de direcciones firmadas


PUERTO = int(os.environ.get("PUERTO", "8765"))
if __name__ == "__main__":
    try:
        servidor = ThreadingHTTPServer(("127.0.0.1", PUERTO), Manejador)
    except OSError:
        sys.exit(f"El servidor ya está arrancado: abre http://localhost:{PUERTO} en el navegador. No hace falta lanzarlo otra vez.")
    print(f"Cabeza conversacional en http://localhost:{PUERTO}  (clave: {'sí' if CLAVE else 'NO'}, agente: {'sí' if AGENTE else 'NO'})", flush=True)
    servidor.serve_forever()
