<div align="center">

# Leo · Agente conversacional interactivo de e‑commerce

### Una minifigura 3D al estilo LEGO® que habla, explica, construye y recomienda productos, por voz.

**Comercio conversacional · Agente de voz con IA · Avatar 3D · Recomendación de productos · Hecho con three.js, ElevenLabs Agents y Claude**

[**▶ Demo en vivo**](https://cabeza-lego.olmedcr.workers.dev) · [Cómo funciona](#cómo-funciona) · [Arquitectura](#arquitectura) · [Arrancarlo en local](#arrancarlo-en-local) · [Read in English](README.md)

<img src="maquetas/iphone-navidad.jpg" alt="Leo, agente de voz con cabeza de minifigura LEGO en 3D, en un iPhone" width="720">

</div>

> **Proyecto de fan.** Leo es una demo independiente. No está hecha, patrocinada ni aprobada por el Grupo LEGO. LEGO® y los nombres de producto son marcas de sus dueños. Las fotos de producto se cargan desde la tienda oficial y toda compra se hace allí.

---

## Índice

1. [La idea en una línea](#la-idea-en-una-línea)
2. [Quién es Leo](#quién-es-leo)
3. [Qué le puedes pedir](#qué-le-puedes-pedir)
4. [Cómo funciona](#cómo-funciona)
5. [Arquitectura](#arquitectura)
6. [Las capas, una a una](#las-capas-una-a-una)
7. [Las herramientas de Leo](#las-herramientas-de-leo)
8. [De un dibujo a ladrillos](#de-un-dibujo-a-ladrillos)
9. [El mazo de productos](#el-mazo-de-productos)
10. [Arrancarlo en local](#arrancarlo-en-local)
11. [Publicarlo](#publicarlo)
12. [Estructura del proyecto](#estructura-del-proyecto)
13. [Seguridad y honestidad desde el diseño](#seguridad-y-honestidad-desde-el-diseño)
14. [Por qué importa para el comercio electrónico](#por-qué-importa-para-el-comercio-electrónico)
15. [Glosario](#glosario)

---

## La idea en una línea

**Un dependiente con el que hablas y que enseña en vez de soltar texto.**

Casi todos los chatbots de tienda responden con párrafos. Leo responde con una cara, una voz y cosas en pantalla: una torre de ladrillos que explica una idea, un modelo que se monta solo paso a paso o un mazo de tarjetas de producto que se descartan deslizando. La conversación mueve la interfaz y la interfaz mantiene la conversación corta.

---

## Quién es Leo

Leo es un personaje, no un widget.

- **Quién es.** Un obrero alegre de LEGO City. Le encantan las instrucciones, cree en su cuadrilla, se agobia un poco cuando hay demasiadas opciones y sueña en secreto con construir algo sin manual.
- **Cómo habla.** Una frase corta cada vez, en español de España y con voz enérgica. Dice «¡Increíble!» más de lo que debería.
- **Qué es.** Una IA, y lo dice si se lo preguntan. Tiene personalidad, historia y límites por escrito, con el método de los *11 controles* para agentes de voz que suenan humanos (identidad, propósito, historia, público, objetivos, carácter, tono, voz, valores, hábitos y memoria).
- **Cómo es.** Solo una cabeza amarilla de minifigura con su taco arriba. Se puede poner casco de obra, pelo, casco de astronauta clásico, sombrero vaquero, gorra o gorro de Navidad.

<p align="center">
  <img src="maquetas/piezas-cabeza.png" alt="Leo con seis piezas para la cabeza modeladas en Blender" width="520">
</p>

---

## Qué le puedes pedir

| Le dices | Leo | En pantalla |
|---|---|---|
| «Hola» | Se presenta y te pregunta el nombre | Cambia de expresión al hablar; la boca sigue su voz real |
| «Ponte el casco» | Se pone una pieza | La pieza cae sobre su cabeza y encaja |
| «¿Cómo funciona internet?» | Lo explica en tres o cuatro frases | Una torre de ladrillos con nombre; tocas uno y lees qué significa |
| «Constrúyeme un árbol» | Lo diseña por capas | El modelo se monta ladrillo a ladrillo; se gira arrastrando y se acerca con la rueda |
| «Enséñame a montarlo» | Te guía paso a paso | «Paso 3 de 5», y espera a que le digas que ya está |
| «Un regalo de Navidad, menos de cien euros» | Elige de dos a cuatro sets y explica el primero | Un mazo de tarjetas apiladas; deslizas para descartar y tocas para ir a la tienda |
| «¿Cuál es tu canción?» | La pone | Un reproductor con forma de ladrillo con el vídeo oficial; Leo cabecea al compás |

<table>
<tr>
<td><img src="maquetas/explica-internet-ficha.jpg" alt="Leo explica cómo funciona internet con una torre de ladrillos con nombre" width="260"></td>
<td><img src="maquetas/leo-coche.jpg" alt="Leo construye un coche de ladrillos en 3D" width="260"></td>
<td><img src="maquetas/mazo-de-productos.jpg" alt="Mazo de tarjetas de producto deslizables recomendadas por Leo" width="260"></td>
</tr>
<tr>
<td align="center"><b>Explica</b></td>
<td align="center"><b>Construye</b></td>
<td align="center"><b>Recomienda</b></td>
</tr>
</table>

---

## Cómo funciona

Toda la experiencia es un bucle. Hablas, el agente decide qué decir **y** qué enseñar, y la página convierte esa decisión en una animación.

```mermaid
sequenceDiagram
    autonumber
    actor Tú
    participant Página as Página web (three.js)
    participant EL as ElevenLabs Agents
    participant LLM as Claude (LLM)

    Tú->>Página: hablas o escribes
    Página->>EL: audio en directo (WebSocket)
    EL->>EL: voz a texto
    EL->>LLM: transcripción + personaje + herramientas
    LLM-->>EL: respuesta + llamadas a herramientas
    EL-->>Página: herramienta de cliente, p. ej. construir(…)
    Página->>Página: monta el modelo y lleva la cabeza a la esquina
    EL-->>Página: audio de la voz (texto a voz)
    Página->>Página: la boca sigue el audio y la cara pone la emoción
    Página-->>Tú: Leo habla mientras caen los ladrillos
    Tú->>Página: descartas una tarjeta
    Página->>EL: aviso de contexto («ahora ve…»)
```

Tres ideas hacen que parezca vivo:

1. **El agente nunca dibuja.** Solo llama a herramientas pequeñas y bien descritas. La página controla cada píxel, así que el resultado siempre sale bien y con estilo.
2. **La cara es continua.** Cada expresión es un conjunto de números (ángulo de cejas, párpado, ancho de boca, sonrisa, dientes…) que se mezclan en cada fotograma, así que Leo nunca salta de un dibujo a otro.
3. **La pantalla reparte el trabajo.** Cuando aparece algo, Leo se hace pequeño en la esquina inferior derecha y sigue hablando: la vista va al contenido y la voz lo explica.

---

## Arquitectura

```mermaid
flowchart LR
    subgraph Navegador["Navegador · index.html"]
        direction TB
        UI["Barra de conversación<br/>voz + texto"]
        Cabeza["Cabeza 3D<br/>torno three.js + cara en lienzo"]
        Escena["Escena<br/>ladrillos · tarjetas · reproductor"]
        Cliente["@elevenlabs/client<br/>herramientas de cliente"]
        UI --> Cliente
        Cliente --> Cabeza
        Cliente --> Escena
    end

    subgraph Nube["Nube"]
        direction TB
        Worker["Cloudflare Worker<br/>archivos estáticos"]
        Agente["Agente de ElevenLabs<br/>voz a texto · turnos · texto a voz"]
        Claude["Claude<br/>razonamiento + herramientas"]
        BC["Base de conocimiento<br/>historia de Leo"]
        Agente <--> Claude
        Agente --- BC
    end

    Tienda[("Tienda oficial<br/>fichas y fotos de producto")]

    Worker -->|index.html · accesorios.glb · tienda.json| Navegador
    Cliente <-->|WebSocket · solo orígenes permitidos| Agente
    Escena -->|fotos de producto| Tienda
    Escena -.->|«Añadir a la bolsa» abre| Tienda
```

| Pieza | Tecnología | Papel |
|---|---|---|
| Página | three.js 0.170, JavaScript sin frameworks, un solo HTML | Pinta la cabeza, los ladrillos y la interfaz; ejecuta cada herramienta de cliente |
| Agente de voz | ElevenLabs Agents, modelo `eleven_v4_turbo`, voz Liam | Escucha, decide cuándo hablar y habla |
| Cerebro | Claude (`claude-sonnet-5-5`) a través de ElevenLabs | Personaje, respuestas y llamadas a herramientas |
| Memoria del personaje | Base de conocimiento de ElevenLabs | Historia de Leo, inyectada en el prompt |
| Piezas 3D | Blender + Python → glTF (`accesorios.glb`) | Piezas para la cabeza, que se descargan al usarlas |
| Catálogo | `tienda.json` | Ocho sets con precio, piezas, edad, foto y enlace a la tienda |
| Alojamiento | Cloudflare Workers, archivos estáticos | Sirve la página en todo el mundo |

---

## Las capas, una a una

```mermaid
flowchart TB
    C1["1 · Personaje<br/>personalidad, historia, límites, tono"]
    C2["2 · Conversación<br/>voz que entra, turnos, voz que sale"]
    C3["3 · Decisiones<br/>qué herramienta y con qué datos"]
    C4["4 · Escena<br/>ladrillos, tarjetas, reproductor, piezas"]
    C5["5 · Cara<br/>expresiones, boca, mirada, colocación"]
    C1 --> C2 --> C3 --> C4 --> C5
```

### 1 · Personaje
`agente/genera_agente.py` escribe el prompt de sistema en siete secciones fijas (Personality, Environment, Tone, Goal, Guardrails, Tools, Error handling), con menos de 8.000 caracteres, y lo comprueba con un validador. La historia larga (su cuadrilla, su capataz Ramiro, su piso encima de la pizzería) vive en `agente/historia.md` y se sube a la base de conocimiento, para que el prompt siga corto.

### 2 · Conversación
ElevenLabs se encarga del micrófono, del reconocimiento de voz, de las interrupciones y de la voz sintética. La página se conecta directamente a un agente público que solo acepta conexiones desde la web publicada y desde localhost, con un tope diario.

### 3 · Decisiones
Claude lee la conversación y elige una herramienta. La descripción de cada herramienta es un pequeño manual: para qué sirve, cuándo usarla, cómo rellenarla y qué decir mientras funciona. Las instrucciones largas viven ahí, no en el prompt.

### 4 · Escena
La página convierte cada llamada en algo visible: una torre de ladrillos, un modelo, un mazo de tarjetas, un reproductor o una pieza en la cabeza. Todo entra y sale animado: los ladrillos caen con un pequeño bote, los modelos viejos encogen y las tarjetas se reparten.

### 5 · Cara
La cara se dibuja en un lienzo 2D que envuelve la cabeza 3D. Se mezclan catorce estados en cada fotograma, los párpados parpadean y, mientras Leo habla, la boca se abre y se cierra con el volumen real del audio. El lienzo solo se vuelve a pintar cuando algo cambia.

---

## Las herramientas de Leo

| Herramienta | Qué hace | Cuándo la usa Leo |
|---|---|---|
| `expresion` | Cambia la cara: feliz, risa, guiño, pensando, escéptico, sorprendido, triste, serio, molesto, enfadado, furioso, reposo | Casi en cada turno, justo antes de hablar |
| `ponerse` | Se pone o se quita una pieza en la cabeza | Cuando se lo piden o viene a cuento |
| `construir` | Enseña una maqueta: torre de **explicación** u **objeto** | «¿Cómo funciona X?» · «Constrúyeme un Y» |
| `ver_paso` | Avanza una construcción guiada hasta un paso | Cuando le dices que has terminado un paso |
| `recomendar` | Enseña un mazo de tarjetas de producto | «¿Me recomiendas algo?» · «Un regalo para…» |
| `cancion` | Abre o cierra el reproductor | «¿Cuál es tu canción?» |

```mermaid
stateDiagram-v2
    [*] --> Hablando
    Hablando --> Explicando: construir (explicacion)
    Hablando --> Construyendo: construir (objeto)
    Construyendo --> Guiado: guiado = true
    Guiado --> Guiado: ver_paso(n + 1)
    Hablando --> Recomendando: recomendar
    Recomendando --> Recomendando: deslizar una tarjeta
    Hablando --> Musica: cancion
    Explicando --> Hablando: cambio de tema
    Construyendo --> Hablando: cambio de tema
    Guiado --> Hablando: último paso
    Recomendando --> Hablando: última tarjeta descartada
    Musica --> Hablando: cerrar el reproductor
    note right of Hablando
        Cabeza a tamaño completo.
        En los demás estados
        la cabeza va a la esquina.
    end note
```

---

## De un dibujo a ladrillos

Si le pides a un modelo de lenguaje las coordenadas de cada ladrillo, salen bloques toscos. Si le pides que **dibuje**, salen formas que se reconocen. Así que Leo dibuja el objeto con letras, una por tetón y color, y la página hace la ingeniería.

```
Árbol visto desde arriba, nivel a nivel (planta)    Coche visto de lado, corte a corte (perfil)

niveles 1-4   ........   tronco                     ............
              ...MM...                              ...AAAAAA...   techo
              ...MM...                              ..ACCACCA...   ventanillas
nivel 5       ..VVVV..   la copa crece              AAAAAAAAAAAA   carrocería
              .VVVVVV.                              RAAAAAAAAAAY   pilotos y faros
niveles 6-7   VVVRVVVV   una manzana                ..KK....KK..   ruedas
```

```mermaid
flowchart LR
    A["Leo dibuja<br/>una letra por tetón"] --> B["Expande repeticiones<br/>«*3» = tres niveles"]
    B --> C["Rejilla de colores<br/>niveles × filas × tetones"]
    C --> D["Empaquetado voraz<br/>primero el ladrillo más grande<br/>4×2 → 1×1"]
    D --> E["Juntas cruzadas<br/>los niveles alternos giran<br/>y empiezan por el otro lado"]
    E --> F["Geometría compartida<br/>una malla por tamaño"]
    F --> G["Animación<br/>caída, frenada, bote"]
```

- **Dos formas de dibujar.** *Planta* para cosas de pie o redondas (árboles, casas, torres). *Perfil* para cosas alargadas (coches, barcos, animales).
- **Reglas de constructor de verdad.** Ladrillos lo más grandes posible, juntas alternas entre niveles como en un muro y nada flotando.
- **Barato de pintar.** Cada tamaño de ladrillo se construye una vez y se comparte, y cada color es un solo material, así que un modelo de 70 ladrillos casi no cuesta.
- **Modo guiado.** Cada nivel es un paso. Leo te dice qué piezas van y dónde, y te espera.

<table>
<tr>
<td><img src="maquetas/leo-arbol.jpg" alt="Árbol de ladrillos diseñado por el agente" width="260"></td>
<td><img src="maquetas/construye-casita.jpg" alt="Casa de ladrillos montada paso a paso" width="260"></td>
<td><img src="maquetas/explica-electricidad.jpg" alt="Explicación de la electricidad con ladrillos con nombre" width="260"></td>
</tr>
</table>

---

## El mazo de productos

Las recomendaciones salen como un mazo de tarjetas, como ya se navega en el móvil.

- **Apiladas.** Las de detrás asoman, un poco más pequeñas y giradas a izquierda y derecha.
- **Deslizables.** Arrastras la de arriba hacia un lado y sale volando; la siguiente sube mientras arrastras. Un arrastre corto la devuelve a su sitio. También vale con las flechas.
- **Conversacionales.** Al descartar una, la página le dice a Leo cuál estás viendo ahora, para que la comente.
- **Honestas.** Cada tarjeta lleva foto, nombre, piezas, edad y precio, con la fecha en que se miró. «Añadir a la bolsa» abre la ficha oficial en otra pestaña; Leo nunca vende ni cobra nada.

```mermaid
flowchart LR
    Q["Tú: regalo de Navidad,<br/>menos de 100 €"] --> R["Leo elige de 2 a 4 sets<br/>de tienda.json"]
    R --> D["Aparece el mazo,<br/>el favorito arriba"]
    D -->|deslizas| N["Sube la siguiente<br/>Leo sabe cuál ves"]
    D -->|tocas el botón| S["Se abre la tienda oficial<br/>en otra pestaña"]
    N --> D
```

---

## Arrancarlo en local

Necesitas una cuenta de ElevenLabs con un agente creado a partir de `agente/`, y Python 3.

```bash
git clone https://github.com/cristobalolmedo-visualms/interactive-ecommerce-conversation-agent-lego.git
cd interactive-ecommerce-conversation-agent-lego
cp .env.ejemplo .env.local          # rellena AGENT_ID y KB_ID
export ELEVENLABS_API_KEY=...        # en tu terminal, nunca en el repositorio
python3 servidor.py                  # y abre http://localhost:8765
```

Opciones útiles en la dirección:

| Opción | Efecto |
|---|---|
| `?foto` | Cabeza quieta, de frente y sin parpadear: para capturas |
| `?foto&giro=1.5` | Igual, girada de lado |
| `?puesto=casco` | Empieza con una pieza puesta |
| `?ajustes` | Enseña el interruptor de transcripción y el selector de voz |

Regenerar las piezas 3D con Blender:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b -P accesorios.py
```

Crear o actualizar el agente con la definición de `agente/`:

```bash
cd agente
python3 genera_agente.py             # escribe agente.json y comprueba el tamaño del prompt
python3 sube_historia.py             # sube la historia a la base de conocimiento
python3 crear_agente.py [agent_id]   # lo crea, o lo actualiza si le pasas un id
```

## Publicarlo

```bash
cp index.html accesorios.glb tienda.json cloudflare/public/
cd cloudflare && npx wrangler deploy
```

Si cambias las herramientas del agente, publica la página a la vez: una página antigua no entiende herramientas nuevas.

---

## Estructura del proyecto

```
.
├── index.html              # toda la experiencia: cabeza 3D, escena, tarjetas, reproductor, herramientas
├── accesorios.py           # script de Blender: casco, pelo, astronauta, vaquero, gorra, gorro de Navidad
├── accesorios.glb          # piezas exportadas (se cargan al usarlas)
├── tienda.json             # catálogo de productos para el mazo
├── servidor.py             # servidor local mínimo
├── agente/
│   ├── genera_agente.py    # personaje, prompt en siete secciones, los 11 controles
│   ├── agente.json         # definición del agente generada
│   ├── historia.md         # historia de Leo (base de conocimiento)
│   ├── sube_historia.py    # sube la historia
│   └── crear_agente.py     # configuración del agente y sus herramientas
├── cloudflare/             # Worker y archivos publicados
├── cabeza.py · caras.py    # primeros estudios de cabeza y caras en Blender
├── caras/ · renders/       # texturas de caras y renders
└── maquetas/               # capturas y maquetas en móvil
```

---

## Seguridad y honestidad desde el diseño

- **Ninguna clave en el repositorio.** Las claves viven en tu entorno o en los secretos de Cloudflare; `.env.local` está ignorado.
- **Agente cerrado.** Solo acepta conexiones desde la web publicada y desde localhost, con un tope diario de conversaciones.
- **Dice que es una IA.** Leo nunca afirma ser una persona.
- **Insultos solo de juguete.** Si le insultas se enfada por fases y contesta con insultos de ladrillo, nunca sobre el cuerpo, la familia, el origen, el sexo, la religión, la edad o una discapacidad, y nunca a niños ni a alguien que lo está pasando mal.
- **Los temas serios apagan el personaje.** Nada de bromas sobre duelos, enfermedades o urgencias; ante una urgencia remite al 112.
- **Venta sin presión.** Los precios llevan la fecha en que se miraron, Leo no promete existencias y la compra siempre se hace en la tienda oficial.

---

## Por qué importa para el comercio electrónico

| Chatbot clásico | Leo |
|---|---|
| Párrafos de texto | Una frase y algo que mirar |
| Una lista de enlaces | Un mazo de tarjetas de producto que se desliza |
| «Funciona así:» y un muro de texto | Un modelo que se explica o se monta solo |
| Sin cara | Un personaje con voz, cara e historia |
| Lees | Hablas, miras y tocas |

El mismo patrón sirve para cualquier catálogo: un personaje con una voz clara, un puñado de herramientas visuales y una página que convierte cada llamada en movimiento.

---

## Glosario

| Término | Significado |
|---|---|
| **Herramienta de cliente** | Una función que se ejecuta en el navegador cuando el agente decide llamarla |
| **Planta / perfil** | Vista desde arriba / vista de lado: las dos formas en que Leo dibuja un modelo |
| **Construcción guiada** | Un modelo que se enseña nivel a nivel mientras Leo te dice qué colocar |
| **Mazo** | La pila de tarjetas de producto que se deslizan |
| **Base de conocimiento** | Documentos que el agente puede leer; aquí, la historia de Leo |
| **11 controles** | Lista para diseñar un personaje de voz: identidad, propósito, historia, público, objetivos, carácter, tono, voz, valores, hábitos y memoria |

---

<div align="center">

**Palabras clave:** comercio conversacional · venta por voz · asistente de compra con IA · agente de voz · ElevenLabs Agents · Claude · avatar 3D con three.js · avatar animado · proyecto de fan de LEGO · minifigura · tarjetas de producto · tarjetas deslizables · narrativa interactiva · constructor de ladrillos · Blender con Python · Cloudflare Workers

Hecho por [Cris Olmedo](https://github.com/cristobalolmedo-visualms) · Proyecto de fan, sin relación con el Grupo LEGO

</div>
