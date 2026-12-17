"""Puntuación 0-100 con criterio escrito. Nada de notas inventadas.

- Gancho inicial (25): categorías de gancho en la primera frase
  (pregunta 5, promesa 7, dato 5, tensión 4, revelación 4, superlativo 3;
  se suma y se topa en 25) y que el gancho llegue en los primeros 2 s del clip
  (por construcción empieza en 0).
- Claridad sin contexto (20): frases de 6-20 palabras, pocas muletillas,
  ritmo de 1.6 a 3.2 palabras/segundo.
- Emoción y tensión (15): palabras emocionales y de tensión es/en, y
  preguntas dentro del fragmento que mantienen la duda.
- Dato fuerte (15): números, porcentajes, dinero, magnitudes.
- Cierre (15): termina en pregunta, conclusión o frase corta contundente;
  penaliza terminar en conjunción o frase larguísima.
- CTA (10): invita a comentar, seguir o entrar al video largo/completo.
"""
import re

PUNTOS_GANCHO = {"pregunta": 5, "promesa": 7, "dato": 5, "tension": 4,
                 "revelacion": 4, "superlativo": 3}
MULETILLAS = {"eh", "este", "pues", "o sea", "um", "uh", "like", "you know"}
EMOCION = {"increíble", "increible", "miedo", "amor", "odio", "feliz",
           "triste", "sorpresa", "increíble", "amazing", "fear", "love",
           "hate", "happy", "sad", "surprise", "shocking", "incredible",
           "never", "nunca", "secret", "secreto", "danger", "peligro"}
CIERRE = re.compile(r"\b(por eso|en resumen|así que|asi que|recuerda|"
                    r"that's why|in short|remember|so)\b", re.I)
DATO = re.compile(r"(\d|%|por ciento|percent|millones|million|miles|"
                  r"thousand|dólares|dollars|euros|pesos)", re.I)
TENSION = {"pero", "problema", "error", "peligro", "cuidado", "but",
           "problem", "mistake", "danger", "warning", "stop", "nunca",
           "never"}
CTA = re.compile(r"\b(video largo|video completo|entra a ver|comenta|"
                 r"comentarios|sígueme|sigueme|suscríbete|suscribete|"
                 r"watch the full|full video|comment|follow me|subscribe)\b",
                 re.I)


def puntuar(c):
    motivos = []
    gancho = min(25, sum(PUNTOS_GANCHO.get(x, 0)
                         for x in c["categorias_gancho"]))
    if gancho:
        motivos.append("gancho: " + ", ".join(c["categorias_gancho"]))

    palabras = [p["w"].lower().strip(".,?!") for p in c["palabras"]]
    n = max(1, len(palabras))
    largos = [len(f["palabras"]) for f in c["frases"]]
    buenas = sum(1 for x in largos if 6 <= x <= 20) / max(1, len(largos))
    muletillas = sum(1 for w in palabras if w in MULETILLAS) / n
    ritmo = n / max(1.0, c["duracion"])
    ritmo_ok = 1.0 if 1.6 <= ritmo <= 3.2 else 0.4
    claridad = round(20 * (0.5 * buenas + 0.3 * ritmo_ok
                           + 0.2 * max(0.0, 1 - muletillas * 10)))
    motivos.append(f"claridad: frases ok {buenas:.0%}, ritmo {ritmo:.1f} pal/s")

    preguntas = c["texto"].count("?")
    emocion = min(15, round(3 * sum(1 for w in palabras if w in EMOCION))
                  + min(4, 2 * sum(1 for w in palabras if w in TENSION))
                  + min(3, preguntas))
    if emocion:
        motivos.append(
            f"emoción/tensión: {preguntas} pregunta(s) y palabras de tensión")

    datos = len(DATO.findall(c["texto"]))
    dato = min(15, 5 * datos)
    if datos:
        motivos.append(f"dato fuerte: {datos} dato(s) numérico(s)")

    ultima = c["frases"][-1]["texto"].strip()
    cierre = 5
    if ultima.endswith("?"):
        cierre = 15
        motivos.append("cierre: termina en pregunta que invita a comentar")
    elif CIERRE.search(ultima):
        cierre = 13
        motivos.append("cierre: frase de conclusión")
    elif len(c["frases"][-1]["palabras"]) <= 10:
        cierre = 11
        motivos.append("cierre: frase final corta y contundente")
    if palabras and palabras[-1] in {"y", "o", "pero", "and", "or", "but"}:
        cierre = max(0, cierre - 8)
        motivos.append("cierre: penalizado, termina en conjunción")

    cta = 10 if CTA.search(c["texto"]) else 0
    if cta:
        motivos.append("cta: invita a comentar/seguir o al video largo")

    desglose = {"gancho": gancho, "claridad": claridad, "emocion": emocion,
                "dato_fuerte": dato, "cierre": cierre, "cta": cta}
    return {"nota": min(100, sum(desglose.values())), "desglose": desglose,
            "motivos": motivos}
