# Errores y soluciones

## 2026-12-17 — Prueba con video real propio de ejemplo
Video propio generado para el proyecto (guion original, narración sintetizada
con flite, fondo generado, 2:15, 1280x720), fuera del repo. Resultado:
3 clips verticales 1080x1920 con subtítulos palabra por palabra verificados
con ffprobe y fotograma (palabra actual en amarillo, fondo desenfocado).

- **Fallo**: faster-whisper rompía al abrir el MP4
  (`TypeError: open() got an unexpected keyword argument 'metadata_errors'`,
  incompatibilidad con la versión de PyAV instalada).
  **Solución** en `transcribe.py`: extraer el audio 16 kHz mono con FFmpeg y
  pasarlo a Whisper como arreglo NumPy, sin PyAV. Reprobado: transcripción OK.
- **Lento**: corte de 3 clips en 158 s (CPU limitada de esta máquina).
  **Optimización** en `cut.py`: desenfocar el fondo a 270x480 y escalar,
  mismo efecto visual. Corte bajó a 124 s; total 187 s → 153 s para 2:15 de
  video (transcripción tiny: ~21 s). En una PC normal debería ir más rápido;
  queda por medir con el largo real de 8-9 min.
- **Video corto** (4 s): avisó «demasiado corto», exit 1, sin inventar clips. OK.
- **Video sin voz** (silencio, -91 dB): avisó «sin voz clara», exit 1. OK.
- **Sin `--propio`**: rechazado con explicación, exit 2. OK.

Clips de la prueba (notas con desglose en el reporte de la salida):
1. 62/100, 0:00-0:33, «Why do 90 % of people waste money…?»
2. 62/100, 0:47-1:20, «How can you learn a new skill in only 30 days…?»
3. 59/100, 1:38-2:14, «The real danger is building something nobody asked for.»

## Prueba v0.2.0 con video real propio (2026-12-17)
Video propio de ejemplo de 134,7 s, con `--estilo neon --recortar-pausas
--max-dur 90 --clips 3`: salieron 3 clips 1080x1920 verificados
automáticamente (notas 63, 64 y 60), con miniaturas JPG, reporte HTML,
hashtags y caché de transcripción creada. Tiempo total 201,8 s en esta
máquina (transcripción 24,6 s; corte 169,6 s). Sin errores; el corte es la
parte lenta y queda anotado para optimizar.
