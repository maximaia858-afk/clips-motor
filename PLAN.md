# PLAN — clips-motor

## Objetivo
Motor propio y gratis, tipo Opus Clip: toma un video largo **propio o con licencia clara**
y saca los 3 a 5 fragmentos con más potencial viral, en vertical 1080×1920,
con subtítulos palabra por palabra quemados y un reporte con nota y motivo de cada clip.

## Regla madre
Solo videos propios o con licencia clara. Nunca series, películas ni videos de otros
canales. Sin declaración de propiedad (`--propio`) el motor rechaza el video y lo reporta.

## Pasos y estado
- [x] Paso 0: estructura, plan, git local, GitHub Actions (pruebas sin video real).
- [x] Paso 0b: repo en GitHub creado: https://github.com/maximaia858-afk/clips-motor
      (nació privado y el dueño pidió hacerlo **público** el 2026-12-17; quedó público).
      Pendiente: subir el código (push/upload) cuando el motor esté probado.
- [x] Paso 1: auditoría de herramientas en `docs/skills.md` (semáforo) y skills propias en `skills/`.
- [x] Paso 2: motor por módulos en `src/clips_motor/` (entrada, transcripción, ganchos,
      puntuación, corte vertical, subtítulos, reporte, registro anti-duplicados).
- [x] Paso 3a: pruebas automáticas (puntuación, ganchos, subtítulos, registro).
- [x] Paso 3b: prueba con video real propio de ejemplo generado para el proyecto
      (narración propia sintetizada, sin material ajeno) + video sin voz y video corto.
- [ ] Paso 3c: prueba con un largo propio real de 8-9 minutos — **bloqueado**: falta que
      santi pase el archivo. Sin esa prueba no hay release v0.1.
- [x] Paso 4: entrada por carpeta (tanda), registro de procesados, lista clip→canal.
      El motor no opera cuentas ni sube nada.

## Riesgos
- Transcripción: Whisper local (faster-whisper, modelo tiny/base) es gratis pero en PC
  modesta tarda; se mide el tiempo por video y se reporta.
- Encuadre: sin detección de caras (OpenCV queda en amarillo, ver docs/skills.md) se usa
  fondo desenfocado del mismo video; nunca se deforma ni se cortan cabezas.
- Ganchos: la puntuación es heurística con criterio escrito en el código, no una promesa viral.
- Derechos: la declaración `--propio` es del dueño; el motor no puede verificar autoría solo.

## Reglas de trabajo
- `main` siempre funciona. Cada parte nueva en su rama, se une solo probada.
- Commits pequeños: un cambio por commit, mensaje con qué y por qué.
- Issues por tarea/bug; se cierran solo probados (en GitHub cuando esté conectado;
  mientras tanto, la lista viva está en este plan).
- Releases v0.1, v0.2… cuando saque clips buenos con video real propio.
- Nunca contraseñas, tokens, llaves ni videos pesados en Git. Videos fuera del repo.


## v0.2.0 (motor más potente)
- [x] Candidatos 10-90 s configurables, puntuación con tensión/preguntas/CTA,
      recorte de pausas, voz realzada, estilos de subtítulos, caché de
      transcripción, tanda en paralelo, miniaturas, reporte HTML, hashtags,
      verificación automática de clips y configuración JSON.
- [x] GitHub a fondo: badges, Actions de pruebas+lint, workflow de release por
      tag, plantillas de issues/PR, CONTRIBUTING, SECURITY y CHANGELOG.
- [ ] Release v0.2.0: solo tras subir la v2 y que Actions pase; el tag lo crea
      el dueño o su agente en GitHub.
