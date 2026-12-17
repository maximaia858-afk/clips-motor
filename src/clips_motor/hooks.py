"""Detección de ganchos y candidatos de 30 a 60 segundos.

Un gancho es una frase con promesa fuerte, dato sorprendente, pregunta,
tensión o revelación (español e inglés). Cada candidato empieza en la frase
gancho y termina en un límite de frase entre 30 y 60 segundos, donde se
resuelve o queda la duda. Nunca se corta una frase a la mitad.
"""
import re

PATRONES = {
    "pregunta": [r"\?", r"^(por qué|por que|qué|que|cómo|como|cuándo|cuando|"
                 r"why|how|what|when|who)\b"],
    "promesa": [r"\b(te voy a|vas a|aprender|descubr|secreto|truco|nunca|"
                r"siempre|nadie te|sin gastar|gratis|you will|learn|secret|"
                r"trick|never|always|nobody|free)\b"],
    "dato": [r"\d", r"\b(por ciento|percent|millones|miles|million|thousand|"
             r"dólares|dolares|dollars|euros|pesos)\b"],
    "tension": [r"\b(pero|sin embargo|problema|error|peligro|cuidado|"
                r"but|however|problem|mistake|danger|warning|stop)\b"],
    "revelacion": [r"\b(la verdad|resulta que|en realidad|lo que nadie|"
                   r"the truth|turns out|actually|what nobody)\b"],
    "superlativo": [r"\b(el mejor|la mejor|el peor|más grande|increíble|"
                    r"increible|best|worst|biggest|amazing|incredible)\b"],
}
_COMPILADOS = {k: [re.compile(p, re.I) for p in v] for k, v in PATRONES.items()}


def detectar(texto):
    """Categorías de gancho presentes en una frase."""
    return [cat for cat, pats in _COMPILADOS.items()
            if any(p.search(texto) for p in pats)]


def frases(palabras):
    """Agrupa palabras en frases por puntuación final o pausa larga."""
    resultado, actual = [], []
    for i, p in enumerate(palabras):
        actual.append(p)
        pausa = (palabras[i + 1]["start"] - p["end"]) if i + 1 < len(palabras) else 0
        if p["w"].rstrip().endswith((".", "?", "!", "…")) or pausa > 0.9:
            resultado.append(actual)
            actual = []
    if actual:
        resultado.append(actual)
    return [{"texto": " ".join(p["w"] for p in f),
             "inicio": f[0]["start"], "fin": f[-1]["end"], "palabras": f}
            for f in resultado if f]


def candidatos(palabras, min_dur=30.0, max_dur=60.0):
    """Candidatos que empiezan en una frase gancho, sin cortar frases."""
    fs = frases(palabras)
    salida = []
    for i, f in enumerate(fs):
        cats = detectar(f["texto"])
        if not cats:
            continue
        fin, j = f["fin"], i
        while j + 1 < len(fs) and fs[j + 1]["fin"] - f["inicio"] <= max_dur:
            j += 1
            fin = fs[j]["fin"]
            if fin - f["inicio"] >= min_dur:
                break
        dur = fin - f["inicio"]
        if dur < min_dur:
            continue
        trozo = fs[i:j + 1]
        salida.append({
            "inicio": round(f["inicio"], 3), "fin": round(fin, 3),
            "duracion": round(dur, 3), "gancho": f["texto"],
            "categorias_gancho": cats,
            "texto": " ".join(x["texto"] for x in trozo),
            "frases": trozo,
            "palabras": [p for x in trozo for p in x["palabras"]],
        })
    return salida
