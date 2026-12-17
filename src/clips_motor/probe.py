"""Entrada: verificar duración, resolución y audio con voz."""
import json
import re
import subprocess


class ErrorEntrada(Exception):
    pass


def _run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def inspeccionar(ruta):
    """Devuelve dict con duración, ancho, alto y si hay pista de audio."""
    p = _run(["ffprobe", "-v", "error", "-show_format", "-show_streams",
              "-of", "json", str(ruta)])
    if p.returncode != 0:
        raise ErrorEntrada(f"No se pudo leer el video: {ruta}")
    datos = json.loads(p.stdout)
    video = next((s for s in datos["streams"] if s["codec_type"] == "video"), None)
    audio = next((s for s in datos["streams"] if s["codec_type"] == "audio"), None)
    if video is None:
        raise ErrorEntrada("El archivo no tiene pista de video.")
    return {
        "duracion": float(datos["format"]["duration"]),
        "ancho": int(video["width"]),
        "alto": int(video["height"]),
        "tiene_audio": audio is not None,
    }


def verificar_voz(ruta, info):
    """Sin voz clara se avisa y se para: volumen medio y silencios."""
    if not info["tiene_audio"]:
        raise ErrorEntrada("El video no tiene audio: sin voz no hay clips. Se para.")
    p = _run(["ffmpeg", "-i", str(ruta), "-af", "volumedetect",
              "-f", "null", "-"])
    m = re.search(r"mean_volume:\s*(-?[\d.]+) dB", p.stderr)
    medio = float(m.group(1)) if m else -99.0
    if medio < -45:
        raise ErrorEntrada(
            f"Audio demasiado bajo o sin voz clara (volumen medio {medio} dB). "
            "Se para.")
    return medio
