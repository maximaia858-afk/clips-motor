"""Subtítulos ASS palabra por palabra, palabra actual destacada.

Grupos de 3-4 palabras; un evento por palabra con esa palabra en amarillo
y negrita. Tiempos relativos al inicio del clip. Legible en móvil:
fuente grande, borde grueso, zona baja segura del vertical 1080x1920.
"""

ESTILOS = {
    # nombre: (fuente, tamaño, color base, color destacado, margen inferior)
    "clasico": ("Arial", 72, "&H00FFFFFF", "&H0000FFFF", 420),
    "neon": ("Arial Black", 76, "&H00FFFFFF", "&H00FF00FF", 460),
    "minimalista": ("Arial", 56, "&H00FFFFFF", "&H0000D7FF", 300),
}

CABECERA = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Clip,{fuente},{tamano},{base},{destacado},&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,5,2,2,60,60,{margen},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def tiempo_ass(segundos):
    segundos = max(0.0, segundos)
    h = int(segundos // 3600)
    m = int(segundos % 3600 // 60)
    s = segundos % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def _escapar(texto):
    return texto.replace("\\", "").replace("{", "(").replace("}", ")")


def generar_ass(palabras, inicio_clip, grupo=4, estilo="clasico"):
    """ASS completo para las palabras del clip (tiempos absolutos)."""
    if estilo not in ESTILOS:
        raise ValueError(f"Estilo desconocido: {estilo}")
    fuente, tamano, base, destacado, margen = ESTILOS[estilo]
    cabecera = CABECERA.format(fuente=fuente, tamano=tamano, base=base,
                               destacado=destacado, margen=margen)
    lineas = [cabecera]
    for g in range(0, len(palabras), grupo):
        trozo = palabras[g:g + grupo]
        for k, p in enumerate(trozo):
            partes = []
            for j, q in enumerate(trozo):
                w = _escapar(q["w"])
                partes.append(r"{\c" + destacado + r"&\b1}" + w + r"{\r}" if j == k else w)
            ini = tiempo_ass(p["start"] - inicio_clip)
            fin = tiempo_ass(max(p["end"], p["start"] + 0.08) - inicio_clip)
            lineas.append(
                f"Dialogue: 0,{ini},{fin},Clip,,0,0,0,,{' '.join(partes)}")
    return "\n".join(lineas) + "\n"
