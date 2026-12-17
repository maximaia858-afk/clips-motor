# clips-motor

[![pruebas](https://github.com/maximaia858-afk/clips-motor/actions/workflows/tests.yml/badge.svg)](https://github.com/maximaia858-afk/clips-motor/actions/workflows/tests.yml)
[![release](https://img.shields.io/github/v/release/maximaia858-afk/clips-motor)](https://github.com/maximaia858-afk/clips-motor/releases)

Motor propio y gratis tipo Opus Clip: de un video largo **propio** saca los fragmentos
con más potencial viral, en vertical 1080×1920, con subtítulos palabra por palabra.

## Qué hace
1. Verifica el video (duración, resolución, audio con voz). Sin voz clara avisa y para.
2. Transcribe local con Whisper (faster-whisper), palabra por palabra con tiempos.
3. Detecta ganchos (promesa, dato sorprendente, pregunta, tensión, revelación) y arma
   candidatos de 30 a 60 segundos que empiezan en la frase gancho.
4. Puntúa cada candidato de 0 a 100 con criterio escrito en el código y explica la nota.
5. Corta los 3 a 5 mejores con FFmpeg, vertical con fondo desenfocado del mismo video
   (sin deformar ni cortar cabezas), audio parejo y subtítulos quemados sincronizados.
6. Entrega carpeta por video: clips + `reporte.md`/`reporte.json` con nota, inicio, fin,
   gancho, títulos sugeridos honestos y lista clip→canal.

## Regla madre
Solo videos propios o con licencia clara. Hay que declararlo con `--propio`;
sin eso el motor rechaza el video. Nunca series, películas ni videos de otros canales.

## Instalación
Requisitos: Python 3.10+, FFmpeg/ffprobe en el PATH.

```bash
python3 -m venv .venv
.venv/bin/pip install faster-whisper   # transcripción local y gratis (MIT)
```

El motor en sí usa solo la librería estándar de Python + FFmpeg.

## Uso
```bash
# Un video
PYTHONPATH=src .venv/bin/python -m clips_motor procesar mi-largo.mp4 --propio --salida salida/

# Tanda completa por carpeta (no reprocesa lo ya hecho)
PYTHONPATH=src .venv/bin/python -m clips_motor carpeta largos/ --propio --salida salida/

# Opciones útiles (v0.2)
#   --clips 5            cuántos clips máximo (1 a 10)
#   --modelo base        modelo Whisper: tiny (rápido) o base (mejor)
#   --idioma es          idioma de la transcripción
#   --min-dur 30 --max-dur 90   duración del clip configurable hasta 90 s
#   --estilo neon        subtítulos: clasico, neon o minimalista
#   --recortar-pausas    acorta pausas largas entre palabras
#   --paralelo 2         videos en paralelo en modo carpeta
#   --config motor.json  configuración en JSON (ver config.py)
#   --transcripcion x.json  usar transcripción ya hecha (palabra por palabra)
```

Salida por video: `salida/<nombre>/clip-01-*.mp4`, portadas `clip-01.jpg`,
`reporte.md`, `reporte.html`, `reporte.json` y `transcripcion.json`. Cada clip
se verifica automáticamente (1080x1920, audio, duración, volumen) antes de
entregarse. El registro anti-duplicados vive en `salida/registro.json` y la
caché de transcripción en `salida/.cache-transcripcion/`.

## Pruebas
```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
GitHub Actions corre estas pruebas (sin video real) en cada push.
La prueba con video real propio se hace local y queda en `docs/errores.md`.
