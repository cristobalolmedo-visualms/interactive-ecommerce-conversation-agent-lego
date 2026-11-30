// Intermediario con ElevenLabs: la clave vive como secreto del Worker y nunca llega al navegador.
const API = "https://api.elevenlabs.io";

const json = (datos, status = 200) =>
  new Response(JSON.stringify(datos), { status, headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" } });

async function eleven(env, ruta) {
  const r = await fetch(API + ruta, { headers: { "xi-api-key": env.ELEVENLABS_API_KEY } });
  if (!r.ok) {
    const detalle = await r.json().catch(() => ({}));
    throw new Error(`ElevenLabs respondió ${r.status}. ${detalle?.detail?.message ?? ""}`.trim());
  }
  return r.json();
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (!url.pathname.startsWith("/api/")) return new Response("No encontrado", { status: 404 });
    if (!env.ELEVENLABS_API_KEY || !env.AGENT_ID) return json({ error: "Faltan los secretos ELEVENLABS_API_KEY o AGENT_ID." }, 500);
    // solo se atiende a la propia página, no a otras webs
    const origen = request.headers.get("Origin");
    if (origen && origen !== url.origin) return json({ error: "Origen no permitido." }, 403);
    try {
      if (request.method === "GET" && url.pathname === "/api/sesion") {
        const r = await eleven(env, `/v1/convai/conversation/get-signed-url?agent_id=${env.AGENT_ID}`);
        return json({ signedUrl: r.signed_url });
      }
      if (request.method === "GET" && url.pathname === "/api/voces") {
        const [agente, lista] = await Promise.all([eleven(env, `/v1/convai/agents/${env.AGENT_ID}`), eleven(env, "/v2/voices?page_size=100")]);
        const voces = (lista.voices ?? []).map((v) => {
          const l = v.labels ?? {};
          const espanol = (v.verified_languages ?? []).some((x) => (x.language ?? "").startsWith("es")) || l.language === "es";
          return { id: v.voice_id, nombre: v.name, categoria: v.category, genero: l.gender, espanol };
        }).sort((a, b) => Number(b.espanol) - Number(a.espanol) || a.nombre.localeCompare(b.nombre));
        return json({ actual: agente.conversation_config.tts.voice_id, voces });
      }
      // Fijar la voz por defecto del agente cambia la cuenta de ElevenLabs: en la versión pública no se permite.
      if (url.pathname === "/api/voz") return json({ error: "En la versión pública no se puede fijar la voz por defecto; elige la voz en el desplegable." }, 403);
      return json({ error: "No encontrado." }, 404);
    } catch (e) {
      return json({ error: e.message }, 502);
    }
  },
};
