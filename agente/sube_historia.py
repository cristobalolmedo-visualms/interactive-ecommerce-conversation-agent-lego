"""Sube agente/historia.md a la base de conocimiento de ElevenLabs y guarda su identificador en ../.env.local (KB_ID).

Uso: (set -a && . ~/Desktop/11labs/.env.local && . ../.env.local && set +a && python3 sube_historia.py)
Después hay que relanzar crear_agente.py <agent_id> para que el agente use el documento nuevo.
"""
import json, os, re, sys, urllib.error, urllib.request
from pathlib import Path

aqui = Path(__file__).parent
req = urllib.request.Request("https://api.elevenlabs.io/v1/convai/knowledge-base/text", method="POST",
                             data=json.dumps({"name": "Historia de Leo", "text": (aqui / "historia.md").read_text(encoding="utf-8")}).encode("utf-8"),
                             headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
try:
    with urllib.request.urlopen(req, timeout=60) as r:
        kb = json.loads(r.read())["id"]
except urllib.error.HTTPError as e:
    print(f"HTTP {e.code}: {e.read().decode('utf-8')[:800]}"); sys.exit(1)
env = aqui.parent / ".env.local"
texto = re.sub(r"^KB_ID=.*\n?", "", env.read_text(), flags=re.M).rstrip("\n") + f"\nKB_ID={kb}\n"
env.write_text(texto)
print("documento subido")
