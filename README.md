# Interactive E-commerce Conversation Agent (LEGO)

Leo es una cabeza de minifigura en 3D que habla por voz, cambia de cara, construye cosas con ladrillos, explica cómo funcionan y recomienda sets de una tienda en un mazo de tarjetas.

**Demo:** https://cabeza-lego.olmedcr.workers.dev

> Proyecto de fan y demostración. No está hecho, patrocinado ni aprobado por el Grupo LEGO. LEGO® y los nombres de producto son marcas de sus dueños; las fotos de producto se cargan desde la tienda oficial y la compra siempre se hace allí.

![Leo recomendando sets](maquetas/mazo-de-productos.jpg)

## Qué hace

| Le pides | Qué pasa en pantalla |
|---|---|
| Hablar con él | Contesta con voz (ElevenLabs Agents, modelo Claude) y cambia de expresión: feliz, risa, guiño, pensando, escéptico, sorprendido, triste, serio, molesto, enfadado y furioso |
| «Ponte el casco» | Se encaja en la cabeza una pieza: casco de obra, pelo, astronauta, vaquero, gorra o gorro de Navidad |
| «Explícame cómo funciona internet» | Monta una torre de ladrillos con nombre; al tocar un ladrillo sale su explicación |
| «Constrúyeme un árbol» | Dibuja el objeto por capas y la página lo convierte en ladrillos con las juntas cruzadas |
| «Enséñame a montarlo» | Lo enseña paso a paso y avanza cuando le dices que ya está |
| «¿Me recomiendas algo para regalar?» | Saca un mazo de tarjetas de producto; se descartan deslizando a los lados y el botón abre la tienda |
| «¿Cuál es tu canción?» | Abre un reproductor con forma de ladrillo con el vídeo oficial |

Con una maqueta, una tarjeta o la canción en pantalla, la cabeza se hace pequeña y baja a la esquina. Las maquetas se giran arrastrando y se acercan con la rueda o pellizcando.

## Cómo está hecho

- **Página** ([index.html](index.html)): un solo archivo con three.js. La cabeza es un torno con el perfil de la pieza real y la cara se dibuja en un lienzo, así que las expresiones se interpolan en vez de cambiar de imagen. La boca sigue el audio real de la voz.
- **Piezas de la cabeza** ([accesorios.py](accesorios.py)): modeladas con Python en Blender y exportadas a `accesorios.glb`. Solo se descargan la primera vez que Leo se pone algo.
- **Agente** ([agente/](agente/)): personalidad, historia y herramientas de Leo. `genera_agente.py` escribe el prompt (siete secciones, menos de 8.000 caracteres) y `crear_agente.py` monta la configuración del agente con sus herramientas de cliente: `expresion`, `ponerse`, `construir`, `ver_paso`, `recomendar` y `cancion`.
- **Tienda** ([tienda.json](tienda.json)): catálogo de ejemplo con ocho sets, precio y foto vistos en la tienda oficial el 30/11/2026. Los precios no se actualizan solos.
- **Publicación** ([cloudflare/](cloudflare/)): Cloudflare Workers con archivos estáticos.
- **Local** ([servidor.py](servidor.py)): servidor mínimo que sirve la página y sus archivos y lista las voces de ElevenLabs con la clave de tu entorno.

## Ponerlo en marcha

Necesitas una cuenta de ElevenLabs con un agente creado a partir de `agente/`.

```bash
cp .env.ejemplo .env.local     # y rellena AGENT_ID y KB_ID
export ELEVENLABS_API_KEY=…    # en tu entorno, nunca en el repositorio
python3 servidor.py            # abre http://localhost:8765
```

Añadir `?foto` a la dirección deja la cabeza quieta y de frente para capturas; `?puesto=casco` la saca con una pieza puesta.

Para regenerar las piezas:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b -P accesorios.py
```

Para publicar:

```bash
cp index.html accesorios.glb tienda.json cloudflare/public/
cd cloudflare && npx wrangler deploy
```

## Seguridad

- Ninguna clave vive en el repositorio. `.env.local` y los secretos de Cloudflare están fuera.
- El agente desplegado es público pero solo acepta conexiones desde la web publicada y desde localhost, con un tope diario de conversaciones.
- Leo dice que es una IA si se le pregunta, no vende ni cobra nada, y avisa de que los precios pueden haber cambiado.
