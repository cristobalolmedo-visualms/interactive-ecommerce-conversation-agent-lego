"""Crea o actualiza en ElevenLabs el agente de la cabeza conversacional a partir de agente.json.

Uso (la clave se lee del entorno, nunca va en el código):
  (set -a && . ~/Desktop/11labs/.env.local && set +a && python3 crear_agente.py)            # crea
  (set -a && . ~/Desktop/11labs/.env.local && set +a && python3 crear_agente.py <agent_id>) # actualiza
"""
import json, os, sys, urllib.error, urllib.request
from pathlib import Path

API = "https://api.elevenlabs.io/v1/convai/agents"
LLM = os.environ.get("LLM", "claude-sonnet-5-5")           # cualquier modelo de la tabla de la skill agents (Anthropic, OpenAI…)
VOZ = os.environ.get("VOZ", "TX3LPaxmHKxFdv7VOQHJ")        # Liam, voz joven y enérgica incluida en el plan gratuito; la página puede cambiarla por conversación
d = json.loads(Path(__file__).with_name("agente.json").read_text(encoding="utf-8"))
TIPOS = {"string": "string", "boolean": "boolean", "integer": "integer", "number": "number"}
# catálogo de la tienda (datos vistos en la tienda oficial): la página pinta la tarjeta con el mismo archivo
TIENDA = json.loads(Path(__file__).parent.parent.joinpath("tienda.json").read_text(encoding="utf-8"))
CATALOGO = " ".join(f"{x['id']}: {x['nombre']} ({x['tema']}), {x['precio']}, {x['piezas']} piezas, edad {x['edad']}; {x['gancho']}." for x in TIENDA["productos"])

cuerpo = {
    "name": "Leo · cabeza conversacional",
    "tags": ["avatar-lego", "demo"],
    "conversation_config": {
        "agent": {
            "first_message": d["primer_mensaje"],
            "language": "es",
            "prompt": {
                "prompt": d["prompt"], "llm": LLM, "temperature": 0.9, "timezone": "Europe/Madrid",
                # historia del personaje (control 03): documento corto, se inyecta entero en el prompt
                "knowledge_base": ([{"type": "text", "name": "Historia de Leo", "id": os.environ["KB_ID"], "usage_mode": "prompt"}]
                                   if os.environ.get("KB_ID") else []),
                "tools": [{
                    "type": "client", "name": "construir",
                    "description": ("Monta en pantalla una maqueta de ladrillos de Lego (tu cara se hace pequeña y baja a una esquina). Hay dos tipos. "
                                    "TIPO «explicacion»: úsalo SIEMPRE que te pidan explicar cómo funciona algo (la electricidad, internet, la IA, un motor…). Descompón el tema en 3 a 6 piezas con nombre, ordenadas de abajo arriba: la primera es la base de la que depende todo y la última, lo que la persona ve o usa. Cada pieza lleva nombre, color, tamano y un detalle de una frase que la persona lee si toca el ladrillo. Después explica en tres o cuatro frases cortas nombrando las piezas en ese orden, con comparaciones de obra. "
                                    "TIPO «objeto»: úsalo cuando te pidan construir algo (un árbol, una casa, un coche, un robot, un animal, un barco…) o enseñar cómo se monta. Lo diseñas con dibujos de letras en el campo capas y eliges en vista cómo los dibujas. Con vista «planta» cada elemento es un nivel visto desde arriba, del suelo hacia arriba (primera fila = fondo, última = frente): va bien para cosas redondas o de pie, como un árbol, una torre, una casa o una tarta. Con vista «perfil» cada elemento es un corte vertical del objeto visto de lado, como un dibujo de perfil (primera fila = lo más alto, última fila = el suelo), y los cortes van del costado cercano al lejano: va bien para cosas alargadas con silueta de lado, como un coche, un tren, un barco, un avión o un animal a cuatro patas. Dentro de cada dibujo las filas van separadas por una barra «/» y cada letra es un tetón: R rojo, A azul, Y amarillo, V verde, L lima, N naranja, B blanco, K negro, M marrón, G gris, C celeste, P rosa, U morado, E beis y el punto es hueco. La página convierte sola las celdas en ladrillos con las juntas cruzadas, así que tú solo piensas en la forma. "
                                    "Cómo se hace bien: antes de escribir, imagina la silueta de frente y de lado; usa una rejilla de 8 a 14 tetones de lado y con todos los dibujos del mismo tamaño de rejilla; en planta, SIEMPRE entre 9 y 16 niveles en total (con cuatro o cinco queda chato y no se reconoce); en perfil, entre 6 y 10 filas de alto y de 4 a 8 cortes de ancho; para repetir un dibujo idéntico escribe «*3» al final de su texto y cuenta como tres; redondea recortando las esquinas de cada nivel; haz que la forma cambie de un nivel a otro (un árbol tiene tronco fino de cuatro niveles o más y una copa que ensancha y vuelve a cerrar; un coche tiene ruedas negras abajo, carrocería larga y cabina más corta encima con cristales celestes; una casa tiene paredes huecas con puerta y ventanas y un tejado que se estrecha nivel a nivel); añade detalles de uno o dos tetones en otro color (ojos, faros, frutas, pomos); nada flota: cada nivel se apoya en el de abajo. "
                                    "Ejemplo de árbol en rejilla de 8 por 8 (diez niveles): tronco «......../......../......../...MM.../...MM.../......../......../........*4», luego copa «......../..VVVV../.VVVVVV./.VVMMVV./.VVMMVV./.VVVVVV./..VVVV../........», dos niveles anchos «..VVVV../.VVVVVV./VVVVVVVV/VVVRVVVV/VVVVVVVV/VVVVVVVV/.VVVVVV./..VVVV..*2», otro como el primero de copa pero todo verde y un remate «......../......../...VV.../..VVVV../..VVVV../...VV.../......../........». Ejemplo de coche en vista perfil, rejilla de 12 de largo por 6 de alto y seis cortes de ancho: costado con ruedas «............/...AAAAAA.../..ACCACCA.../AAAAAAAAAAAA/RAAAAAAAAAAY/..KK....KK..», cuatro cortes centrales sin ruedas «............/...AAAAAA.../..CAAAAAAC../AAAAAAAAAAAA/AAAAAAAAAAAA/............*4» y el otro costado igual que el primero. No copies los ejemplos tal cual: diseña cada objeto pensando en su forma. En tipo objeto deja piezas como lista vacía. "
                                    "Con guiado en true solo aparece el paso uno: úsalo cuando la persona quiera construirlo contigo o aprender a montarlo paso a paso. Cada nivel de altura es un paso: en cada uno di en una o dos frases qué piezas hacen falta y dónde van, espera a que te diga que ya está y entonces llama a ver_paso con el siguiente. Con guiado en false se monta entero y lo comentas en dos frases. "
                                    "Para quitar la maqueta, llámala con la lista de piezas vacía (cuando cambien de tema o te lo pidan)."),
                    "expects_response": False,
                    "parameters": {"type": "object", "required": ["titulo", "tipo", "piezas"], "properties": {
                        "titulo": {"type": "string", "description": "Título corto, por ejemplo «Cómo funciona internet» o «Una casita». Vacío si la desmontas."},
                        "tipo": {"type": "string", "enum": ["explicacion", "objeto"], "description": "explicacion: torre de ladrillos con nombre para explicar un tema; objeto: construcción con forma, diseñada por capas."},
                        "guiado": {"type": "boolean", "description": "Solo en objetos: true para montarlo paso a paso con la persona; false para verlo montarse entero."},
                        "vista": {"type": "string", "enum": ["planta", "perfil"], "description": "Solo en objeto: planta = cada dibujo es un nivel visto desde arriba, del suelo hacia arriba; perfil = cada dibujo es un corte vertical visto de lado, del costado cercano al lejano."},
                        "capas": {"type": "array", "description": "Solo en objeto: los dibujos, en el orden que marca vista. Cada uno es un texto con sus filas separadas por «/» y una letra por tetón (punto = hueco). Todos con la misma rejilla.", "items": {"type": "string", "description": "Un dibujo: filas separadas por «/», una letra por tetón; «*3» al final lo repite."}},
                        "piezas": {"type": "array", "description": "En explicacion: los ladrillos con nombre, de abajo arriba. En objeto: lista vacía (se usa capas). Lista vacía y sin capas para desmontar.", "items": {"type": "object", "required": ["color"], "properties": {
                            "color": {"type": "string", "enum": ["rojo", "azul", "amarillo", "verde", "naranja", "blanco", "negro", "morado", "celeste", "rosa", "lima", "gris", "marron", "beis"], "description": "Color del ladrillo."},
                            "nombre": {"type": "string", "description": "Solo en explicacion: nombre de la pieza, de una a tres palabras, sin cifras."},
                            "tamano": {"type": "integer", "description": "Solo en explicacion: del uno al cuatro, cuánto pesa esa pieza en el tema. La base suele ser la más grande."},
                            "detalle": {"type": "string", "description": "Solo en explicacion: una frase corta que explica esa pieza; se lee al tocar el ladrillo."}}}}}},
                }, {
                    "type": "client", "name": "recomendar",
                    "description": ("Enseña en pantalla un mazo de tarjetas de sets de la tienda oficial de LEGO, apiladas: cada una con su foto, su precio y un botón que abre la tienda para comprarlo. La persona ve la primera y descarta deslizando a un lado para ver la siguiente; cuando descarte una te llegará un aviso con la que ve ahora, y puedes comentarla en una frase. "
                                    "Úsala cuando te pidan una recomendación, un regalo, qué set comprar o si tienes algún producto recomendable. Elige del catálogo de dos a cuatro sets según lo que sepas de la persona (para quién es, edad, gustos, presupuesto, si es para Navidad) y ponlos por orden: el primero es tu recomendación principal. Si te piden uno concreto, manda solo ese. Si no sabes nada de la persona, pregunta antes una sola cosa o saca tus favoritos. "
                                    "Al llamarla di en una o dos frases por qué el primero, como un obrero entusiasta. Los precios son los vistos el " + TIENDA["visto"] + " y pueden haber cambiado: no prometas precio ni existencias, y no digas cifras con números sino con palabras. Tú no vendes ni cobras nada ni hablas en nombre de la empresa: la compra se hace en la tienda oficial. Solo existen estos sets; si piden otro, di que no lo tienes en tu lista. "
                                    "Catálogo: " + CATALOGO + " Con la lista vacía se quitan las tarjetas."),
                    "expects_response": False,
                    "parameters": {"type": "object", "required": ["productos"], "properties": {"productos": {"type": "array", "description": "De uno a cuatro sets del catálogo, por orden de recomendación; lista vacía para quitar las tarjetas.", "items": {"type": "string", "enum": [x["id"] for x in TIENDA["productos"]], "description": "Identificador de un set del catálogo."}}}},
                }, {
                    "type": "client", "name": "cancion",
                    "description": "Pone en pantalla tu canción favorita en un reproductor con forma de ladrillo (el vídeo oficial de «Everything Is Awesome»), o la quita. Úsala cuando te pregunten por tu canción, cuál es tu canción favorita, o te pidan que la pongas o que pongas música. Antes de llamarla di solo una frase corta y alegre, sin cantar ni recitar la letra, porque en cuanto suene ya no se te oye. Mientras suena, el micrófono de la persona está en pausa; la persona la quita cerrando el reproductor.",
                    "expects_response": False,
                    "parameters": {"type": "object", "required": ["accion"], "properties": {"accion": {"type": "string", "enum": ["poner", "quitar"], "description": "poner: empieza a sonar; quitar: cierra el reproductor."}}},
                }, {
                    "type": "client", "name": "ver_paso",
                    "description": "En una construcción guiada, enseña en pantalla los ladrillos hasta el paso indicado. Llámala cuando la persona diga que ya ha puesto las piezas del paso actual (siguiente número) o si quiere volver atrás (número anterior). No hace nada más.",
                    "expects_response": False,
                    "parameters": {"type": "object", "required": ["paso"], "properties": {"paso": {"type": "integer", "description": "Paso hasta el que se enseña la construcción, empezando en uno."}}},
                }, {
                    "type": "client", "name": "ponerse",
                    "description": "Te encaja en la cabeza una pieza de Lego que la persona ve en pantalla, o te la quita. Úsala cuando te pidan ponerte o quitarte algo, o cuando venga a cuento (por ejemplo, el casco para hablar de la obra). Solo llevas una a la vez.",
                    "expects_response": False,
                    "parameters": {"type": "object", "required": ["pieza"], "properties": {"pieza": {
                        "type": "string", "enum": ["casco", "pelo", "astronauta", "vaquero", "gorra", "navidad", "nada"],
                        "description": "casco: casco de obra naranja; pelo: pelo castaño; astronauta: casco de astronauta azul con la correa de la barbilla rajada; vaquero: sombrero vaquero; gorra: gorra verde; navidad: gorro rojo de Navidad; nada: quitarse lo que lleve"}}},
                }, {
                    "type": "client", "name": "expresion",
                    "description": "Cambia la cara que la persona ve en pantalla. Úsala justo antes de responder cuando la emoción cambie. No hace nada más.",
                    "expects_response": False,
                    "parameters": {"type": "object", "required": ["estado"], "properties": {"estado": {
                        "type": "string", "enum": ["feliz", "risa", "guino", "pensando", "esceptico", "sorprendido", "triste", "serio", "molesto", "enfadado", "furioso", "reposo"],
                        "description": "feliz: alegría o saludo; risa: algo gracioso; guino: complicidad; pensando: va a razonar; esceptico: no le cuadra; sorprendido: algo inesperado; triste: una pena; serio: tema grave o límite; molesto: desprecio o insistencia; enfadado: insulto o insistencia; furioso: ya le han colmado; reposo: cara neutra"}}},
                }],
            },
        },
        "tts": {"voice_id": VOZ, "model_id": "eleven_v4_turbo", "stability": 0.3},   # estabilidad baja = voz más expresiva
        "turn": {"turn_eagerness": "normal", "turn_timeout": 8},
        "conversation": {"max_duration_seconds": 600},
    },
    "platform_settings": {
        # permite que la página elija la voz en cada conversación y que se pueda conversar solo por texto
        "overrides": {"conversation_config_override": {"tts": {"voice_id": True}, "conversation": {"text_only": True}}},
        "evaluation": {"criteria": [{"id": c["nombre"], "name": c["nombre"], "type": "prompt", "conversation_goal_prompt": c["pregunta"]}
                                    for c in d["analisis"]["criterios"]]},
        "data_collection": {x["campo"]: {"type": TIPOS[x["tipo"]], "description": x["descripcion"]} for x in d["analisis"]["datos"]},
        "guardrails": {"version": "1", "prompt_injection": {"is_enabled": True}},
    },
}
agent_id = sys.argv[1] if len(sys.argv) > 1 else None
req = urllib.request.Request(f"{API}/{agent_id}" if agent_id else f"{API}/create", data=json.dumps(cuerpo).encode("utf-8"),
                             method="PATCH" if agent_id else "POST",
                             headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
try:
    with urllib.request.urlopen(req, timeout=60) as r:
        print(json.loads(r.read()).get("agent_id", agent_id))
except urllib.error.HTTPError as e:
    print(f"HTTP {e.code}: {e.read().decode('utf-8')[:1500]}"); sys.exit(1)
