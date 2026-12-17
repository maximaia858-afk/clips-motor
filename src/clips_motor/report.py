"""Reporte por video: nota, inicio, fin, gancho, títulos y clip→canal.

Salida en Markdown, JSON y HTML (con miniaturas si existen).
"""
import html
import json
import re
from pathlib import Path

CANALES = ["TikTok", "Facebook Reels", "YouTube Shorts"]


def titulos(gancho):
    """Títulos honestos derivados del gancho real, sin inventar promesas."""
    base = " ".join(gancho.strip().split())
    if len(base) > 70:
        base = base[:67].rsplit(" ", 1)[0] + "…"
    base = base[0].upper() + base[1:] if base else base
    return [base, base.rstrip(".") + " 👀"]


def hashtags(gancho, texto=""):
    """Hashtags honestos desde palabras clave reales del fragmento."""
    base = ["#clips", "#videoLargo"]
    claves = {"inteligencia": "#InteligenciaArtificial", "ia": "#IA",
              "productividad": "#Productividad", "dinero": "#Dinero",
              "herramientas": "#Herramientas", "truco": "#Trucos",
              "trucos": "#Trucos", "trabajo": "#Trabajo",
              "tiempo": "#AhorraTiempo", "money": "#Money",
              "ai": "#AI", "productivity": "#Productivity"}
    palabras = set(re.findall(r"[a-záéíóúñ]+", (gancho + " " + texto).lower()))
    for palabra, tag in claves.items():
        if palabra in palabras and tag not in base:
            base.append(tag)
    return base[:6]


def _mmss(s):
    return f"{int(s // 60)}:{int(s % 60):02d}"


def escribir(carpeta, video, info, clips, tiempos):
    carpeta = Path(carpeta)
    datos = {"video": str(video), "info": info, "tiempos_seg": tiempos,
             "clips": []}
    lineas = [f"# Reporte de clips — {Path(video).name}", "",
              f"Video propio declarado por el dueño. Duración "
              f"{_mmss(info['duracion'])}, {info['ancho']}x{info['alto']}. "
              f"Tiempos (s): {tiempos}", ""]
    for i, c in enumerate(clips):
        canal = CANALES[i % len(CANALES)]
        entrada = {"archivo": c["archivo"], "nota": c["nota"],
                   "desglose": c["desglose"], "motivos": c["motivos"],
                   "inicio": c["inicio"], "fin": c["fin"],
                   "duracion": c["duracion"], "gancho": c["gancho"],
                   "titulos": titulos(c["gancho"]), "canal_sugerido": canal,
                   "hashtags": hashtags(c["gancho"], c.get("texto", "")),
                   "miniatura": c.get("miniatura"),
                   "verificacion": c.get("verificacion")}
        datos["clips"].append(entrada)
        lineas += [f"## {c['archivo']} — nota {c['nota']}/100",
                   f"- Inicio {_mmss(c['inicio'])} · fin {_mmss(c['fin'])} · "
                   f"{c['duracion']:.0f} s · canal sugerido: {canal} "
                   f"(sirve también para los otros dos)",
                   f"- Gancho: «{c['gancho']}»",
                   f"- Desglose: {c['desglose']}",
                   f"- Por qué: {'; '.join(c['motivos'])}",
                   f"- Títulos honestos: {' | '.join(entrada['titulos'])}",
                   f"- Hashtags: {' '.join(entrada['hashtags'])}", ""]
    (carpeta / "reporte.json").write_text(
        json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    (carpeta / "reporte.md").write_text("\n".join(lineas), encoding="utf-8")
    (carpeta / "reporte.html").write_text(_html(datos), encoding="utf-8")
    return datos


def _html(datos):
    tarjetas = []
    for c in datos["clips"]:
        img = (f'<img src="{html.escape(c["miniatura"])}" alt="">'
               if c.get("miniatura") else "")
        tarjetas.append(
            f'<article>{img}<h2>{html.escape(c["archivo"])} — '
            f'nota {c["nota"]}/100</h2>'
            f'<p>{_mmss(c["inicio"])}–{_mmss(c["fin"])} · '
            f'{c["duracion"]:.0f} s · {html.escape(c["canal_sugerido"])}</p>'
            f'<p><strong>Gancho:</strong> «{html.escape(c["gancho"])}»</p>'
            f'<p>{html.escape("; ".join(c["motivos"]))}</p>'
            f'<p>{html.escape(" | ".join(c["titulos"]))}</p>'
            f'<p>{html.escape(" ".join(c["hashtags"]))}</p></article>')
    return ("<!DOCTYPE html><html lang=\"es\"><head><meta charset=\"utf-8\">"
            "<title>Reporte de clips</title><style>"
            "body{font-family:system-ui;background:#0b1020;color:#eef;margin:2rem}"
            "article{background:#151c33;border-radius:16px;padding:1rem;"
            "margin:1rem 0}img{width:180px;border-radius:12px;float:right}"
            "</style></head><body><h1>Reporte de clips</h1>"
            + "".join(tarjetas) + "</body></html>")
