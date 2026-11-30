<div align="center">

# Leo · Interactive E-commerce Conversation Agent

### A talking 3D LEGO®‑style minifigure that explains, builds and sells, by voice.

**Conversational commerce · Voice AI agent · 3D avatar · Product recommendations · Built with three.js, ElevenLabs Agents and Claude**

[**▶ Live demo**](https://cabeza-lego.olmedcr.workers.dev) · [How it works](#how-it-works) · [Architecture](#architecture) · [Run it locally](#run-it-locally) · [Leer en español](README.es.md)

<img src="maquetas/iphone-navidad.jpg" alt="Leo, a 3D LEGO minifigure head voice agent, running on an iPhone" width="720">

</div>

> **Fan project.** Leo is an independent demo. It is not made, sponsored or endorsed by the LEGO Group. LEGO® and product names are trademarks of their owners. Product photos load from the official store and every purchase happens there.

---

## Contents

1. [The idea in one line](#the-idea-in-one-line)
2. [Meet Leo](#meet-leo)
3. [What you can ask](#what-you-can-ask)
4. [How it works](#how-it-works)
5. [Architecture](#architecture)
6. [The layers, one by one](#the-layers-one-by-one)
7. [The tools Leo can use](#the-tools-leo-can-use)
8. [From a drawing to bricks](#from-a-drawing-to-bricks)
9. [The product deck](#the-product-deck)
10. [Run it locally](#run-it-locally)
11. [Deploy](#deploy)
12. [Project structure](#project-structure)
13. [Safety and honesty by design](#safety-and-honesty-by-design)
14. [Why this matters for e‑commerce](#why-this-matters-for-e-commerce)
15. [Glossary](#glossary)

---

## The idea in one line

**A shop assistant you can talk to, that shows instead of tells.**

Most store chatbots answer with paragraphs. Leo answers with a face, a voice and things on screen: a stack of bricks that explains an idea, a model that builds itself step by step, or a deck of product cards you swipe like a dating app. The conversation drives the interface, and the interface keeps the conversation short.

---

## Meet Leo

Leo is a character, not a widget.

- **Who he is.** A cheerful construction worker from LEGO City. He loves instructions, believes in his crew, panics a little when there are too many options, and secretly dreams of building something without a manual.
- **How he talks.** One short sentence at a time, in Spanish from Spain, with an energetic voice. He says «¡Increíble!» more than he should.
- **What he is.** An AI, and he says so when asked. He has a personality, a backstory and limits written down, following the *11 controls* method for human‑sounding voice agents (identity, purpose, history, audience, goals, character, tone, voice, values, habits and memory).
- **What he looks like.** Just a yellow minifigure head with its stud on top. He can put on a hard hat, hair, a classic space helmet, a cowboy hat, a cap or a Christmas hat.

<p align="center">
  <img src="maquetas/piezas-cabeza.png" alt="Leo with six headgear pieces modelled in Blender" width="520">
</p>

---

## What you can ask

| You say | Leo does | On screen |
|---|---|---|
| «Hola» | Introduces himself and asks your name | Changes expression as he talks; the mouth follows his real voice |
| «Ponte el casco» | Puts on a piece | The piece drops onto his head and clicks into place |
| «¿Cómo funciona internet?» | Explains in three or four sentences | A tower of named bricks; tap one to read what it means |
| «Constrúyeme un árbol» | Designs it layer by layer | The model builds itself brick by brick; drag to rotate, scroll to zoom |
| «Enséñame a montarlo» | Guides you one step at a time | «Step 3 of 5», and waits until you say you are done |
| «Un regalo de Navidad, menos de cien euros» | Picks two to four sets and says why the first | A stacked deck of product cards; swipe to discard, tap to open the store |
| «¿Cuál es tu canción?» | Plays it | A brick‑shaped player with the official video; his head bobs to the beat |

<table>
<tr>
<td><img src="maquetas/explica-internet-ficha.jpg" alt="Leo explains how the internet works with a tower of named bricks" width="260"></td>
<td><img src="maquetas/leo-coche.jpg" alt="Leo builds a car out of bricks in 3D" width="260"></td>
<td><img src="maquetas/mazo-de-productos.jpg" alt="Stack of swipeable product cards recommended by Leo" width="260"></td>
</tr>
<tr>
<td align="center"><b>Explain</b></td>
<td align="center"><b>Build</b></td>
<td align="center"><b>Recommend</b></td>
</tr>
</table>

---

## How it works

The whole experience is one loop. You speak, the agent decides what to say **and** what to show, and the page turns that decision into an animation.

```mermaid
sequenceDiagram
    autonumber
    actor You
    participant Page as Web page (three.js)
    participant EL as ElevenLabs Agents
    participant LLM as Claude (LLM)

    You->>Page: speak or type
    Page->>EL: audio stream (WebSocket)
    EL->>EL: speech to text
    EL->>LLM: transcript + persona + tool list
    LLM-->>EL: reply text + tool calls
    EL-->>Page: client tool call, e.g. construir(…)
    Page->>Page: build the model, move the head to the corner
    EL-->>Page: voice audio (text to speech)
    Page->>Page: mouth follows the audio, face shows the emotion
    Page-->>You: Leo talks while the bricks fall
    You->>Page: swipe a card away
    Page->>EL: contextual update («now looking at…»)
```

Three ideas make it feel alive:

1. **The agent never draws.** It only calls small, well‑described tools. The page owns every pixel, so the result is always on brand and never broken.
2. **The face is continuous.** Expressions are sets of numbers (brow angle, eyelid, mouth width, smile, teeth…) that blend into each other every frame, so Leo never jumps between pictures.
3. **The screen shares the work.** When something appears, Leo shrinks to the bottom‑right corner and keeps talking, so the eye goes to the content and the voice explains it.

---

## Architecture

```mermaid
flowchart LR
    subgraph Browser["Browser · index.html"]
        direction TB
        UI["Talk bar<br/>voice + text"]
        Head["3D head<br/>three.js lathe + canvas face"]
        Stage["Stage<br/>bricks · cards · player"]
        Client["@elevenlabs/client<br/>client tools"]
        UI --> Client
        Client --> Head
        Client --> Stage
    end

    subgraph Cloud["Cloud"]
        direction TB
        Worker["Cloudflare Worker<br/>static files"]
        Agent["ElevenLabs Agent<br/>STT · turn taking · TTS"]
        Claude["Claude<br/>reasoning + tool use"]
        KB["Knowledge base<br/>Leo's backstory"]
        Agent <--> Claude
        Agent --- KB
    end

    Store[("Official store<br/>product pages + images")]

    Worker -->|index.html · accesorios.glb · tienda.json| Browser
    Client <-->|WebSocket · allowed origins only| Agent
    Stage -->|product photos| Store
    Stage -.->|"Add to bag" opens| Store
```

| Piece | Technology | Role |
|---|---|---|
| Page | three.js 0.170, plain JavaScript, one HTML file | Renders the head, the bricks and the UI; runs every client tool |
| Voice agent | ElevenLabs Agents, model `eleven_v4_turbo`, voice Liam | Listens, decides when to speak, speaks |
| Brain | Claude (`claude-sonnet-5-5`) through ElevenLabs | Persona, answers, tool calls |
| Memory of the character | ElevenLabs knowledge base | Leo's backstory, injected into the prompt |
| 3D assets | Blender + Python → glTF (`accesorios.glb`) | Headgear pieces, loaded only when first needed |
| Catalogue | `tienda.json` | Eight sets with price, pieces, age, photo and store link |
| Hosting | Cloudflare Workers static assets | Serves the page worldwide |

---

## The layers, one by one

```mermaid
flowchart TB
    L1["1 · Character<br/>persona, backstory, limits, tone"]
    L2["2 · Conversation<br/>speech in, turn taking, speech out"]
    L3["3 · Decisions<br/>which tool, with which data"]
    L4["4 · Stage<br/>bricks, cards, player, headgear"]
    L5["5 · Face<br/>expressions, mouth, gaze, layout"]
    L1 --> L2 --> L3 --> L4 --> L5
```

### 1 · Character
`agente/genera_agente.py` writes the system prompt in seven fixed sections (Personality, Environment, Tone, Goal, Guardrails, Tools, Error handling), under 8,000 characters, and checks it with a validator. The long backstory (his crew, his boss Ramiro, his flat above the pizzeria) lives in `agente/historia.md` and is uploaded to the knowledge base, so the prompt stays short.

### 2 · Conversation
ElevenLabs handles the microphone stream, speech recognition, interruptions and the synthetic voice. The page connects straight to a public agent that only accepts connections from the published site and localhost, with a daily cap.

### 3 · Decisions
Claude reads the conversation and picks a tool. Each tool description is a small manual: what it is for, when to use it, how to fill it and what to say while it runs. The heavy instructions live there, not in the prompt.

### 4 · Stage
The page turns each tool call into something visible: a tower of bricks, a model, a deck of cards, a video player or a piece on his head. Everything animates in and out: bricks fall with a little bounce, old models shrink away, cards fan out.

### 5 · Face
The face is drawn on a 2D canvas and wrapped on the 3D head. Fourteen expressions are blended every frame, the eyelids blink, and while Leo speaks the mouth opens and closes with the real audio volume. The canvas is only redrawn when something actually changed.

---

## The tools Leo can use

| Tool | What it does | When Leo uses it |
|---|---|---|
| `expresion` | Changes the face: happy, laugh, wink, thinking, sceptical, surprised, sad, serious, annoyed, angry, furious, neutral | Almost every turn, right before speaking |
| `ponerse` | Puts on or takes off a headgear piece | When asked, or when it fits the topic |
| `construir` | Shows a brick model: an **explanation** tower or an **object** | «How does X work?» · «Build me a Y» |
| `ver_paso` | Moves a guided build to a given step | When you say you have finished a step |
| `recomendar` | Shows a deck of product cards | «Any recommendation?» · «A gift for…» |
| `cancion` | Opens or closes the music player | «What's your song?» |

```mermaid
stateDiagram-v2
    [*] --> Talking
    Talking --> Explaining: construir (explicacion)
    Talking --> Building: construir (objeto)
    Building --> Guided: guiado = true
    Guided --> Guided: ver_paso(n + 1)
    Talking --> Recommending: recomendar
    Recommending --> Recommending: swipe a card
    Talking --> Music: cancion
    Explaining --> Talking: change of topic
    Building --> Talking: change of topic
    Guided --> Talking: last step
    Recommending --> Talking: last card discarded
    Music --> Talking: close the player
    note right of Talking
        Full-size head.
        Every other state moves
        the head to the corner.
    end note
```

---

## From a drawing to bricks

Asking a language model for the coordinates of every brick gives clumsy blocks. Asking it to **draw** gives shapes you recognise. So Leo draws the object with letters, one per stud and colour, and the page does the engineering.

```
Tree, top view, level by level (planta)        Car, side view, slice by slice (perfil)

level 1-4   ........   trunk                    ............
            ...MM...                            ...AAAAAA...   roof
            ...MM...                            ..ACCACCA...   windows
level 5     ..VVVV..   canopy grows             AAAAAAAAAAAA   body
            .VVVVVV.                            RAAAAAAAAAAY   tail and head lights
level 6-7   VVVRVVVV   an apple                 ..KK....KK..   wheels
```

```mermaid
flowchart LR
    A["Leo draws<br/>letters per stud"] --> B["Expand repeats<br/>«*3» = three levels"]
    B --> C["Grid of colours<br/>levels × rows × studs"]
    C --> D["Greedy packing<br/>largest brick first<br/>4×2 → 1×1"]
    D --> E["Cross the joints<br/>alternate levels rotate<br/>and start from the other side"]
    E --> F["Shared geometry<br/>one mesh per brick size"]
    F --> G["Animate<br/>fall, ease, bounce"]
```

- **Two ways to draw.** *Top view* suits upright and round things (trees, houses, towers). *Side view* suits long things (cars, boats, animals).
- **Real building rules.** Bricks are as big as possible, joints alternate between levels like a wall, and nothing floats.
- **Cheap to render.** Every brick size is built once and shared, and every colour is one material, so a 70‑brick model costs almost nothing.
- **Guided mode.** Each level is a step. Leo tells you which pieces go where and waits for you.

<table>
<tr>
<td><img src="maquetas/leo-arbol.jpg" alt="Brick tree designed by the agent" width="260"></td>
<td><img src="maquetas/construye-casita.jpg" alt="Brick house built step by step" width="260"></td>
<td><img src="maquetas/explica-electricidad.jpg" alt="Explanation of electricity with named bricks" width="260"></td>
</tr>
</table>

---

## The product deck

Recommendations appear as a stack of cards, the way people already browse on their phones.

- **Stacked.** The cards behind peek out, slightly smaller and rotated left and right.
- **Swipeable.** Drag the top card sideways and it flies off; the next one rises as you drag. A short drag springs back. Arrow keys work too.
- **Conversational.** When you discard a card, the page tells Leo which one you are looking at now, so he can comment on it.
- **Honest.** Each card shows the photo, name, pieces, age and price, plus the date the price was checked. «Add to bag» opens the official product page in a new tab; Leo never sells or charges anything.

```mermaid
flowchart LR
    Q["You: a Christmas gift,<br/>under 100 €"] --> R["Leo picks 2-4 sets<br/>from tienda.json"]
    R --> D["Deck appears,<br/>best pick on top"]
    D -->|swipe| N["Next card rises<br/>Leo hears which one"]
    D -->|tap the button| S["Official store<br/>opens in a new tab"]
    N --> D
```

---

## Run it locally

You need an ElevenLabs account with an agent created from `agente/`, and Python 3.

```bash
git clone https://github.com/cristobalolmedo-visualms/interactive-ecommerce-conversation-agent-lego.git
cd interactive-ecommerce-conversation-agent-lego
cp .env.ejemplo .env.local          # fill in AGENT_ID and KB_ID
export ELEVENLABS_API_KEY=...        # in your shell, never in the repository
python3 servidor.py                  # then open http://localhost:8765
```

Handy URL options:

| Option | Effect |
|---|---|
| `?foto` | Head still and facing forward, no blinking: for screenshots |
| `?foto&giro=1.5` | Same, turned to the side |
| `?puesto=casco` | Starts with a headgear piece on |
| `?ajustes` | Shows the transcript switch and the voice picker |

Regenerate the 3D pieces with Blender:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b -P accesorios.py
```

Create or update the agent from the definition in `agente/`:

```bash
cd agente
python3 genera_agente.py             # writes agente.json and checks the prompt size
python3 sube_historia.py             # uploads the backstory to the knowledge base
python3 crear_agente.py [agent_id]   # creates, or updates if you pass an id
```

## Deploy

```bash
cp index.html accesorios.glb tienda.json cloudflare/public/
cd cloudflare && npx wrangler deploy
```

When you change the tools of the agent, deploy the page at the same time: an old page does not understand new tools.

---

## Project structure

```
.
├── index.html              # the whole experience: 3D head, stage, cards, player, client tools
├── accesorios.py           # Blender script: hard hat, hair, space helmet, cowboy hat, cap, Christmas hat
├── accesorios.glb          # exported pieces (loaded on demand)
├── tienda.json             # product catalogue for the deck
├── servidor.py             # tiny local server
├── agente/
│   ├── genera_agente.py    # persona, prompt in seven sections, the 11 controls
│   ├── agente.json         # generated agent definition
│   ├── historia.md         # Leo's backstory (knowledge base)
│   ├── sube_historia.py    # uploads the backstory
│   └── crear_agente.py     # agent config and tool definitions
├── cloudflare/             # Worker and published files
├── cabeza.py · caras.py    # first Blender head and face studies
├── caras/ · renders/       # face textures and renders
└── maquetas/               # screenshots and device mockups
```

---

## Safety and honesty by design

- **No secrets in the repository.** Keys live in your environment or in Cloudflare secrets; `.env.local` is ignored.
- **Locked‑down agent.** It only accepts connections from the published site and localhost, with a daily conversation cap.
- **Says it is an AI.** Leo never claims to be a person.
- **Toy‑only insults.** If you insult him he gets grumpy in stages and answers with brick‑themed insults, never about bodies, family, origin, sex, religion, age or disability, and never to children or to someone having a bad time.
- **Serious topics switch the act off.** No jokes about grief, illness or emergencies; for emergencies he points to 112.
- **Commerce without pressure.** Prices carry the date they were checked, Leo does not promise stock, and buying always happens in the official store.

---

## Why this matters for e‑commerce

| Classic chatbot | Leo |
|---|---|
| Paragraphs of text | One sentence plus something to look at |
| A list of links | A swipeable deck of product cards |
| «Here is how it works:» and a wall of text | A model that explains or builds itself |
| Faceless | A character with a voice, a face and a story |
| You read | You talk, look and touch |

The same pattern works for any catalogue: a character with a clear voice, a handful of visual tools, and a page that turns tool calls into motion.

---

## Glossary

| Term | Meaning |
|---|---|
| **Client tool** | A function that runs in the browser when the agent decides to call it |
| **Planta / perfil** | Top view / side view: the two ways Leo draws a model |
| **Guided build** | A model shown one level at a time while Leo tells you what to place |
| **Deck** | The stack of product cards you swipe |
| **Knowledge base** | Documents the agent can read; here, Leo's backstory |
| **11 controls** | A checklist to design a voice character: identity, purpose, history, audience, goals, character, tone, voice, values, habits, memory |

---

<div align="center">

**Keywords:** conversational commerce · voice commerce · AI shopping assistant · voice AI agent · ElevenLabs Agents · Claude · three.js 3D avatar · animated avatar · LEGO fan project · minifigure · product recommendation cards · swipe cards · interactive storytelling · brick builder · Blender Python · Cloudflare Workers

Made by [Cris Olmedo](https://github.com/cristobalolmedo-visualms) · Fan project, not affiliated with the LEGO Group

</div>
