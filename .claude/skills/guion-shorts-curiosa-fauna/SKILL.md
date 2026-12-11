---
name: guion-shorts-curiosa-fauna
description: Escribe los guiones (briefs JSON) de los Shorts de Curiosa Fauna a partir de la biblioteca de momentos verificada. Usar en la sala de redacción semanal o cuando se pida escribir, revisar o mejorar un short del canal. Cubre los dos formatos (momento y mito), el gancho, la estructura, el estilo en español de España y el formato exacto del brief que consume cf/montaje_short.py.
---

# Guiones de Shorts — Curiosa Fauna

Antes de escribir, lee también:
- `youtube-scriptwriting` (instalada): principios de retención. Aquí se adaptan a Shorts.
- `verificacion-fauna`: ningún dato entra en un guion sin pasar su protocolo.

## Regla de oro: VÍDEO PRIMERO
Lo que para el dedo es el vídeo: un león cazando engancha, la foto de un camello no.
El dato añade valor, pero el gancho es la imagen. Por eso el orden es siempre:
1. **Elige el momento**: empieza por la lista de mejores momentos sin short
   (`trabajo/top_momentos.txt`, o `python -m cf.biblioteca --top 40`), ordenada por
   `esp` (espectacularidad 1-10 que puso la visión: 9-10 caza, ataque, nacimiento, pelea,
   salto; 6-8 acción clara; 3-5 el animal se mueve sin más). `«…»` resume lo que pasa.
2. **Cuenta lo que pasa en el vídeo** y añade lo curioso que lo explica (por qué lo hace, cómo
   puede, qué récord es). No hace falta partir de una gran curiosidad: el vídeo manda y el texto
   lo acompaña. Si no encuentras nada sorprendente verificable, describe bien lo que pasa.
3. **Escribe** alrededor del momento.
- El animal es el que salga en el clip (el buscador recorre catálogos enteros; la especie la dice la visión).
- El primer plano es SIEMPRE un vídeo (nunca una foto): en `momento` con `esp` ≥ 6, en `mito` ≥ 5.
  Usa los mejores de `trabajo/top_momentos.txt`, de arriba abajo.
- **No se repite**: el clip que abre un short no vuelve a abrir otro nunca, y un clip de relleno no
  vuelve a salir en 30 días (la lista ya quita los usados; el control de calidad lo comprueba).
- Si el dato es fantástico pero ningún clip lo muestra, no sirve para un short.

**Nunca señales lo que no se ve.** Frases como «mira cómo come», «fíjate cómo salta»,
«aquí lo ves cazando» o «en pantalla…» solo se pueden decir si en ESE plano se ve esa
acción (compruébalo en `descripcion`, `acciones` y `momento_destacado` de la biblioteca).
Si el dato habla de algo que el clip no enseña, cuéntalo sin señalar la imagen, sin perder
fuerza: no «Mira cómo come este» sobre un cocodrilo tumbado, sino «Cuando comen, les caen
lágrimas» mientras se ve su ojo. El control de calidad rechaza el guion si la voz señala
una acción (comer, cazar, saltar, volar, nadar, dormir, pelear, llorar…) que no aparece en
los planos elegidos.

## Lo que decide si un Short vive
1. **0–2 s, no deslizar.** El primer plano es el más impactante del material y el
   gancho en pantalla se lee sin sonido. Objetivo: que más del 70 % se quede.
2. **Una sola idea**, ritmo constante, un plano nuevo cada 3–4 s.
3. **Recompensa** al final: el dato más sorprendente se guarda para el cierre
   (en `mito`, la recompensa es la duda: se responde en comentarios y en la descripción).
4. **Bucle**: la última frase conecta con la primera para invitar a volver a verlo.

## Los dos formatos (decidido el 2026-11-30 con las visitas: el reparto lo da trabajo/reparto.txt)
Visitas medianas de los primeros 52 shorts: `momento` 1.271 (los 6 por encima de 1.100, máx. 3.088),
`mito` 1.017 (y el que más «me gusta» por visita, 2,2 %), `por_que` 979, `comparativa` 978, `tarjeta` 561.
Desde ahora solo se escriben `momento` y `mito`. `por_que` y `comparativa` quedan retirados (no escribas
guiones nuevos en esos formatos); su descripción se deja abajo como referencia.
| formato | nombre en el canal | gancho en pantalla | estructura |
|---|---|---|---|
| `por_que` (RETIRADO) | ¿Sabías que…? con voz | «¿Por qué…?» / «¿Cómo…?» sobre algo que se VE | pregunta → explicación en 2 pasos → giro final |
| `comparativa` (RETIRADO) | Comparativa | «X contra Y» / «3 animales que…» | presentación rápida → criterio concreto → ganador sorprendente |
| `mito` | ¿Verdad o mentira? (pregunta abierta) | la afirmación como reto, sin decir «mito» | afirmación → pistas a favor y en contra → pregunta al espectador SIN respuesta |
| `momento` | Un solo momento (sin voz, 6-12 s) | «¿Sabías que…?» o lo que pasa: «La garza se traga un pez entero» | el clip más espectacular, entero, con un cartel de 12-30 palabras que explica lo que se ve |

### Formato `mito` (pregunta abierta, para comentarios)
El vídeo **no da la respuesta**: deja la duda y pide el voto en comentarios. La respuesta
verificada va en la descripción. Si el vídeo responde, no hay gancho ni comentarios.
- **Afirmación que divida a la gente**: algo que suena falso y es verdad, o una creencia que
  todo el mundo da por cierta y no lo es (o solo a medias). Nunca algo obvio.
- **0–2 s**: `gancho_pantalla` = la afirmación como reto, sin la palabra «mito»:
  «Un búho gira la cabeza entera», «Los cocodrilos lloran de verdad».
- **Voz**: (1) la afirmación, con seguridad; (2) 2–3 pistas verificadas que tiran hacia los
  dos lados, ligadas a lo que se ve; (3) cierre que devuelve la pregunta y pide el voto:
  «¿Verdad o mentira? Escríbelo en comentarios.» La última frase termina en «?» o pide el
  comentario, y debe conectar con la primera (bucle).
- **Prohibido delatar la respuesta**: nada de «falso», «mito», «en realidad», «pero no»,
  «la verdad es que…». Las pistas son ciertas, pero ninguna sola resuelve la duda.
- `titulo`: la pregunta, sin spoiler («¿Puede un búho girar la cabeza 360 grados?»).
- `descripcion`: empieza por «👇 Vota en comentarios antes de leer.», una línea en blanco y
  «Respuesta: …» con la explicación (2–3 frases). Todo lo que diga va en `datos` con fuentes.

### Formato `momento` (vídeo primero puro; sustituye a la antigua `tarjeta`)
El formato de los canales de animales que más crecen: un solo momento brutal, corto, que se ve
dos o tres veces seguidas (bucle). Sin voz.
- Va `texto_tarjeta` (15-40 palabras) en lugar de `guion`. El cartel de arriba es siempre
  «¿Sabías que…? #N» (lo pone el montaje): el dato va en el TEXTO, no en el título.
- El texto empieza con la pregunta **«¿Sabías que …?» que ya lleva el dato**, y sigue con 1-2
  frases completas que lo explican y conectan con lo que se ve. Frases bien construidas, sin
  frases sueltas ni datos de relleno. Marca con `**así**` 2-3 palabras clave.
  - MAL: «La lengua de un león está cubierta de espinas huecas que miran hacia atrás, como las de
    un gato. Un estudio de 2018 analizó seis felinos.» (no hay pregunta, el dato bueno se lo
    queda el título y la última frase no aporta nada).
  - BIEN: «¿Sabías que la lengua del león es como una **lija**? Está cubierta de **espinas huecas**
    que miran hacia atrás, como las de un gato, y le sirven para arrancar la carne del hueso.»
- 1-2 planos del MISMO clip, `esp` ≥ 8 si puede ser; entre 6 y 12 s en pantalla en total
  (`hasta - desde`). Elige el tramo donde pasa lo bueno (mira `escenas` y `destacado`).
- `gancho_pantalla`: pon «¿Sabías que…?» (el montaje lo numera: «¿Sabías que…? #26»).
- `titulo`: lo que pasa, como suceso: «La Garza Que Se Traga Un Pez Entero 🐟». Nada de preguntas
  de examen.
- `descripcion`: 3-4 frases con el dato y su explicación, «En pocas palabras: …» y 5-8 hashtags
  del animal y la acción (más texto = más búsquedas). Fuentes en `datos`, como siempre.

### Formato `tarjeta` (RETIRADO el 2026-11-24)
Lo sustituye `momento`: mismo cartel «¿Sabías que…?» sin voz, pero con un vídeo potente en vez
de una foto o un plano tranquilo. No escribas guiones nuevos en formato `tarjeta`.

## Estilo
- Español de España, tuteo, frases cortas, verbos activos. Nada de «increíble» vacío:
  la sorpresa la ponen los datos.
- 55–75 palabras de locución (20–30 s). Cifras con palabras si son cortas («tres corazones»).
- Gancho en pantalla: máximo 6 palabras, sin nombres propios innecesarios.
- Prohibido: dramatizar sufrimiento animal, antropomorfizar con datos falsos,
  afirmaciones sin fuente, clickbait que el vídeo no cumple.
- No repetir animal + ángulo de un short publicado en los últimos 60 días.

## Elegir planos
- 4–6 planos de 2–3 clips, primero el de mayor `esp` (y su tramo más llamativo).
- Las líneas FOTO de la biblioteca son fotografías: puedes usarlas también en los formatos
  con voz (1–2 por short como mucho, 2–4 s cada una); se animan con un barrido lento.
- Usa los tramos `escenas` de la biblioteca: `desde`/`hasta` dentro de una escena.
- Evita clips con `problemas` graves (marca de agua, personas, texto) salvo que no haya otro.
- Puedes repetir un clip con tramos distintos; no repitas el mismo tramo.

## Formato del brief (datos/shorts/pendientes/AAAAMMDD-N-animal.json)
```json
{
  "id": "20261116-1-pulpo",
  "formato": "por_que",
  "animal": "pulpo",
  "gancho_pantalla": "¿Cómo desaparece un pulpo?",
  "guion": "Texto exacto de la locución… (en momento: \"texto_tarjeta\" con **resaltados**)",
  "datos": [{"afirmacion": "…", "fuentes": ["url1", "url2"], "verificado": true}],
  "planos": [{"clave": "pexels:31496835", "desde": 3.0, "hasta": 8.5, "nota": "por qué este plano"}],
  "titulo": "Título con palabra clave al principio (máx. 70 caracteres)",
  "descripcion": "1–2 frases con el dato principal.",
  "etiquetas": ["pulpo", "animales", "curiosidades"]
}
```
Los créditos de los clips los añade el publicador a partir de la biblioteca: no los escribas.

## Lista de comprobación antes de guardar
- [ ] Cada afirmación del guion está en `datos` con 2 fuentes independientes.
- [ ] El primer plano es el visualmente más fuerte y coincide con el gancho.
- [ ] Lo que dice la voz se corresponde con lo que se ve en cada plano, y nunca dice
      «mira / fíjate / aquí…» sobre algo que no sale en la imagen.
- [ ] 55–75 palabras (momento: 12–30); el gancho se entiende sin sonido.
- [ ] Formato asignado según la rotación de la semana.
