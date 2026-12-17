"""Corte con FFmpeg: vertical 1080x1920 sin deformar.

Fondo desenfocado del mismo video arriba y abajo, imagen completa centrada
(nunca se estira ni se cortan cabezas), subtítulos ASS quemados y voz
realzada y pareja: pasa-altos, reducción de ruido suave y loudnorm.
Opcional: recortar pausas largas entre palabras (intervalos de silence.py).
"""
import subprocess
from pathlib import Path


class ErrorCorte(Exception):
    pass


AUDIO = ("highpass=f=80,afftdn=nf=-25,"
         "loudnorm=I=-14:TP=-1.5:LRA=11")


def _vertical(ass_nombre):
    return (
        "[0:v]split=2[bg][fg];"
        # Fondo desenfocado a baja resolución y luego escalado: mismo efecto
        # visual, mucho más rápido en PC modesta que desenfocar a 1080x1920.
        "[bg]scale=270:480:force_original_aspect_ratio=increase,"
        "crop=270:480,gblur=sigma=12,scale=1080:1920,"
        "eq=brightness=-0.08[bgb];"
        "[fg]scale=1080:-2[fgs];"
        "[bgb][fgs]overlay=(W-w)/2:(H-h)/2,"
        f"ass={ass_nombre}[v]"
    )


def cortar(video, inicio, fin, ruta_ass, salida, intervalos=None):
    """Corta [inicio, fin]; con `intervalos` (relativos al clip) quita pausas."""
    video = str(Path(video).resolve())
    salida = str(Path(salida).resolve())
    cwd = str(Path(ruta_ass).resolve().parent)
    comun = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
             "-pix_fmt", "yuv420p", "-r", "30",
             "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", salida]
    if not intervalos or len(intervalos) == 1:
        cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{inicio:.3f}",
               "-i", video, "-t", f"{fin - inicio:.3f}",
               "-filter_complex", _vertical(Path(ruta_ass).name),
               "-map", "[v]", "-map", "0:a", "-af", AUDIO] + comun
    else:
        # Recorte de pausas: tramos de video+audio concatenados, luego el
        # mismo encuadre vertical y subtítulos (ya remapeados) encima.
        n = len(intervalos)
        partes = [f"[0:v]split={n}" + "".join(f"[v{i}]" for i in range(n)),
                  f"[0:a]asplit={n}" + "".join(f"[a{i}]" for i in range(n))]
        for i, (a, b) in enumerate(intervalos):
            partes.append(
                f"[v{i}]trim=start={inicio + a:.3f}:end={inicio + b:.3f},"
                f"setpts=PTS-STARTPTS[vt{i}]")
            partes.append(
                f"[a{i}]atrim=start={inicio + a:.3f}:end={inicio + b:.3f},"
                f"asetpts=PTS-STARTPTS[at{i}]")
        partes.append(
            "".join(f"[vt{i}][at{i}]" for i in range(n))
            + f"concat=n={n}:v=1:a=1[vc][ac]")
        vertical = _vertical(Path(ruta_ass).name).replace("[0:v]", "[vc]")
        partes.append(vertical)
        partes.append(f"[ac]{AUDIO}[a]")
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", video,
               "-filter_complex", ";".join(partes),
               "-map", "[v]", "-map", "[a]"] + comun
    # cwd = carpeta del .ass para referenciarlo por nombre simple (sin escapes)
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    if p.returncode != 0:
        raise ErrorCorte("FFmpeg falló al cortar: " + p.stderr[-400:])
    return salida


def miniatura(clip, salida_jpg, segundo=1.0):
    """Portada vertical 540x960 desde un fotograma del clip ya cortado."""
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{segundo:.2f}",
           "-i", str(Path(clip).resolve()), "-frames:v", "1",
           "-vf", "scale=540:960", "-q:v", "3",
           str(Path(salida_jpg).resolve())]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise ErrorCorte("FFmpeg falló al hacer la miniatura: "
                         + p.stderr[-300:])
    return salida_jpg
