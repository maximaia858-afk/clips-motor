"""Verificación automática de cada clip antes de entregarlo."""
import re
import subprocess
from pathlib import Path

from . import probe


class ErrorVerificacion(Exception):
    pass


def verificar_clip(ruta, duracion_esperada=None, tolerancia=2.5):
    """Comprueba 1080x1920, audio presente, duración y volumen audible."""
    ruta = Path(ruta)
    if not ruta.exists() or ruta.stat().st_size < 10_000:
        raise ErrorVerificacion(f"Clip vacío o casi vacío: {ruta.name}")
    info = probe.inspeccionar(ruta)
    problemas = []
    if (info["ancho"], info["alto"]) != (1080, 1920):
        problemas.append(f"resolución {info['ancho']}x{info['alto']} != 1080x1920")
    if not info["tiene_audio"]:
        problemas.append("sin pista de audio")
    if duracion_esperada is not None and \
            abs(info["duracion"] - duracion_esperada) > tolerancia:
        problemas.append(
            f"duración {info['duracion']:.1f}s, esperada "
            f"{duracion_esperada:.1f}s")
    p = subprocess.run(["ffmpeg", "-i", str(ruta), "-af", "volumedetect",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"mean_volume:\s*(-?[\d.]+) dB", p.stderr)
    volumen = float(m.group(1)) if m else -99.0
    if volumen < -45:
        problemas.append(f"volumen medio demasiado bajo ({volumen} dB)")
    if problemas:
        raise ErrorVerificacion(
            f"{ruta.name}: " + "; ".join(problemas))
    return {**info, "volumen_medio_db": volumen,
            "bytes": ruta.stat().st_size, "ok": True}
