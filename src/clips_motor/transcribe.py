"""Transcripción local con Whisper, palabra por palabra.

Orden: transcripción ya hecha (JSON) > faster-whisper > CLI whisper.
Devuelve lista de palabras: [{"w": str, "start": float, "end": float}, ...]
"""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path


class ErrorTranscripcion(Exception):
    pass


def cargar_json(ruta):
    datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
    palabras = datos["palabras"] if isinstance(datos, dict) else datos
    return [{"w": p["w"].strip(), "start": float(p["start"]), "end": float(p["end"])}
            for p in palabras if p["w"].strip()]


def _audio_numpy(ruta):
    """Audio 16 kHz mono vía FFmpeg (evita el decodificador PyAV)."""
    import wave

    import numpy as np
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "audio.wav"
        p = subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(ruta), "-vn",
             "-ac", "1", "-ar", "16000", str(wav)],
            capture_output=True, text=True)
        if p.returncode != 0:
            raise ErrorTranscripcion("FFmpeg no pudo extraer el audio.")
        with wave.open(str(wav)) as w:
            datos = w.readframes(w.getnframes())
    return np.frombuffer(datos, dtype=np.int16).astype(np.float32) / 32768.0


def _con_faster_whisper(ruta, modelo, idioma):
    from faster_whisper import WhisperModel
    m = WhisperModel(modelo, device="cpu", compute_type="int8")
    segmentos, _ = m.transcribe(_audio_numpy(ruta), language=idioma,
                                word_timestamps=True)
    palabras = []
    for seg in segmentos:
        for w in seg.words or []:
            if w.word.strip():
                palabras.append({"w": w.word.strip(),
                                 "start": round(w.start, 3), "end": round(w.end, 3)})
    return palabras


def _con_cli_whisper(ruta, modelo, idioma):
    with tempfile.TemporaryDirectory() as tmp:
        cmd = ["whisper", str(ruta), "--model", modelo, "--word_timestamps", "True",
               "--output_format", "json", "--output_dir", tmp]
        if idioma:
            cmd += ["--language", idioma]
        p = subprocess.run(cmd, capture_output=True, text=True)
        if p.returncode != 0:
            raise ErrorTranscripcion("El CLI whisper falló: " + p.stderr[-300:])
        salida = next(Path(tmp).glob("*.json"))
        datos = json.loads(salida.read_text(encoding="utf-8"))
    palabras = []
    for seg in datos.get("segments", []):
        for w in seg.get("words", []):
            if w["word"].strip():
                palabras.append({"w": w["word"].strip(),
                                 "start": round(w["start"], 3),
                                  "end": round(w["end"], 3)})
    return palabras


def clave_cache(huella, modelo, idioma):
    """Clave de caché de transcripción: contenido + modelo + idioma."""
    return f"{huella[:16]}-{modelo}-{idioma or 'auto'}.json"


def transcribir(ruta, modelo="tiny", idioma=None, transcripcion=None,
                cache_dir=None, huella=None):
    if transcripcion:
        return cargar_json(transcripcion)
    cache = None
    if cache_dir and huella:
        cache = Path(cache_dir) / clave_cache(huella, modelo, idioma)
        if cache.exists():
            return cargar_json(cache)
    try:
        import faster_whisper  # noqa: F401
        palabras = _con_faster_whisper(ruta, modelo, idioma)
    except ImportError:
        if shutil.which("whisper"):
            palabras = _con_cli_whisper(ruta, modelo, idioma)
        else:
            raise ErrorTranscripcion(
                "No hay Whisper instalado. Instala el gratis y local: "
                "pip install faster-whisper")
    if len(palabras) < 20:
        raise ErrorTranscripcion(
            "Transcripción casi vacía: el video no parece tener voz clara. Se para.")
    if cache is not None:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps({"palabras": palabras},
                                    ensure_ascii=False), encoding="utf-8")
    return palabras
