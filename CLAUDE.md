# Curiosa Fauna — guía para Claude

Canal de YouTube de divulgación sobre animales (@CuriosaFauna-y3s), en español de España.
Este repositorio produce y publica automáticamente:
- 2 Shorts al día (13:00 y 21:00 de España; desde el 2026-12-11).
- 3 vídeos largos al mes (días 1, 11 y 21).

## Principios (no negociables)
1. **Coste cero extra.** Solo se paga Claude Pro y ElevenLabs Starter (30.000 créditos/mes, reservados para vídeos largos). No añadir servicios de pago.
2. **Nada sin verificar.** Todo dato que se publique necesita al menos 2 fuentes fiables guardadas junto al guion (URL incluida).
3. **El material manda.** Primero se reúne y describe el material visual; después se escribe sobre lo que de verdad se ve.
4. **Licencias limpias.** Solo YouTube Creative Commons (CC BY), dominio público (NOAA, NPS, USFWS, NASA…), Wikimedia/Internet Archive con licencia compatible, Pexels/Pixabay y los vídeos gratuitos de Vecteezy (solo por su API oficial, sin IA, con atribución; 500 descargas/mes). Nunca NC ni ND. Toda atribución obligatoria va en la descripción.
5. **Claude solo en tareas de criterio.** La producción diaria (descarga, montaje, render, subida) es código determinista en GitHub Actions y no usa Claude.
6. **Cambios de código por PR.** Los agentes pueden editar `playbook.yaml` y datos, pero los cambios de código se proponen en un PR para revisión humana. Nunca auto-merge.

## Mapa del repositorio
- Shorts (v2, en producción, VÍDEO PRIMERO): `explorador.yml` (00:30 UTC) ejecuta `cf/catalogo.py`: recorre
  los catálogos de animales de Pixabay, Pexels y Vecteezy por páginas (cursores en `datos/biblioteca/cursores.json`),
  criba rápida por miniatura con Gemini, análisis completo de los mejores (espectacularidad 1-10, especie) y
  cuenta para cuántos días queda material bueno sin usar (`python -m cf.biblioteca --stock`). No se repite el clip
  que abre un short; el relleno, no en 30 días →
  `sala-redaccion.yml` (02:30 UTC con repescas a las 04:15 y 06:00; Claude escribe guiones en
  `datos/shorts/pendientes`, con el reparto de formatos que da `cf/rendimiento.py` según las visitas) →
  `programar-shorts.yml` (varias veces al día y al acabar la sala; `cf/programar_shorts.py` sube a YouTube
  PROGRAMADOS los shorts de las próximas 28 h, 13 y 21 h de España; mueve el guion a `datos/shorts/publicados`).
  `publicar-short.yml` solo manual (publica ya).
  Código en `cf/`, montaje en `remotion/`.
- La v1 (`generador_shorts.py`, `generador_video.py`) se retiró el 2026-11-16: no hay respaldo.
  Si no quedan guiones, ese turno se queda sin short (aviso en el run). Un guion que no se puede montar
  pasa a `rechazados/` y se usa el siguiente.
- `planes/`: borradores de temas para vídeos largos (los usa `largo-guion.yml`).
- Vídeos largos (v2): `largo-guion.yml` (Claude escribe el guion 5 días antes; 40-60 % de escenas
  son animaciones propias de `remotion/src/Graficos.tsx` y el resto clips que muestren lo que dice
  la voz, con animación de respaldo) → material en el explorador nocturno (solo entra un clip si
  la visión dice que encaja, 7/10) → `largo-publicar.yml` (dos días antes, sube programado para
  revisarlo en YouTube Studio). Los esquemas de Explainroo (`cf/esquemas.py`) ya no se usan.
  Extras: efectos de sonido propios (`remotion/public/sfx`), cuadros antiguos de dominio público con
  movimiento de cámara (animación `cuadro`), mapas sobre el relieve de la NASA (`cf/relieve.py`),
  temas según lo que busca la gente (`cf/demanda.py`) y retención de largos anteriores (`cf/retencion.py`).
- `spikes/`: pruebas de riesgo técnicas.
- Material: no se usa YouTube (bloqueado desde Actions).

## Ahorro de tokens
- Leer solo los ficheros necesarios; los datos grandes (biblioteca de momentos, métricas) se consultan con scripts que devuelven resúmenes.
- Preferir scripts y APIs REST a servidores MCP.
