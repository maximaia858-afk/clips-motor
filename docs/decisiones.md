# Decisiones

- **Python stdlib + FFmpeg**: el motor no depende de frameworks; solo faster-whisper
  para transcribir. Así corre en una PC modesta y se audita fácil.
- **Declaración `--propio` obligatoria**: el motor no puede verificar autoría;
  la responsabilidad es del dueño y queda registrada en el reporte.
- **Fondo desenfocado en vez de recorte a cara (v0.1)**: nunca deforma ni corta cabezas.
  Detección de caras (OpenCV, amarillo) solo si el encuadre real lo exige.
- **Puntuación heurística explicable**: cada punto de la nota sale de un criterio
  escrito en `src/clips_motor/score.py`; el reporte muestra el desglose.
- **Subtítulos ASS con eventos por palabra**: la palabra actual va destacada en color
  y negrita; grupos de 3-4 palabras, legibles en móvil.
- **Registro por hash del archivo**: ningún video se procesa dos veces y ningún
  fragmento se repite entre clips (candidatos sin solape).
- **Sin subir nada**: el motor produce y verifica; subir lo hace santi o su agente.
