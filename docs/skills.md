# Auditoría de herramientas y skills

Auditoría en solo lectura antes de usar nada de terceros: documentación, licencia,
y búsqueda de exfiltración, lectura de credenciales, comandos destructivos u ofuscación.
Semáforo: 🟢 se usa · 🟡 solo la parte segura · 🔴 no se toca.

| Herramienta | Origen | Licencia | Semáforo | Uso en el motor |
|---|---|---|---|---|
| FFmpeg / ffprobe | ffmpeg.org, ya instalado en el sistema | LGPL 2.1+ (builds con GPL según componentes) | 🟢 | Corte, vertical, fondo desenfocado, loudnorm, quemar subtítulos ASS. Solo binario del sistema, sin instaladores de terceros. |
| faster-whisper | github.com/SYSTRAN/faster-whisper | MIT | 🟢 | Transcripción local palabra por palabra. Código abierto conocido, sin telemetría; descarga el modelo de Hugging Face la primera vez. |
| CTranslate2 | github.com/OpenNMT/CTranslate2 (dependencia de faster-whisper) | MIT | 🟢 | Motor de inferencia local, sin red en tiempo de ejecución. |
| Whisper (OpenAI) | github.com/openai/whisper | MIT | 🟢 | Alternativa si ya está instalado como CLI; no se instala por defecto (trae PyTorch, pesado). |
| whisper.cpp | github.com/ggerganov/whisper.cpp | MIT | 🟡 | Alternativa ligera en C++; solo si faster-whisper no rinde en la PC. Requiere compilar: no se ejecuta ningún instalador sin auditar el binario. |
| OpenCV (detección de caras) | opencv.org | Apache 2.0 | 🟡 | Licencia limpia, pero pesado y el encuadre con fondo desenfocado ya cumple sin deformar. Queda fuera de v0.1; se reevalúa si el encuadre lo pide. |
| Skills de terceros sin auditar / instaladores opacos | varios | desconocida | 🔴 | No se instala nada sin auditoría completa. |

## Skills propias (en `skills/`)
Creadas para lo repetido, sin código de terceros:
- `transcribir` — Whisper local palabra por palabra y guardado junto al video.
- `puntuar-fragmentos` — ganchos y nota 0-100 con criterio escrito.
- `encuadrar-vertical` — 1080×1920 con fondo desenfocado, sin deformar.
- `quemar-subtitulos` — ASS palabra por palabra con la actual destacada.
- `verificar-clips` — chequeo de cada clip antes de entregar.
