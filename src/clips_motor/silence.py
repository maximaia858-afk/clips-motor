"""Pausas: detección con FFmpeg y recorte de huecos entre palabras.

El recorte usa los tiempos de la transcripción: todo hueco entre palabras
mayor que `umbral` se acorta a `dejar` segundos. Devuelve los intervalos a
conservar (relativos al inicio del clip) y las palabras remapeadas, para que
los subtítulos sigan sincronizados tras el recorte.
"""
import re
import subprocess


def detectar_silencios(ruta, ruido_db=-35, min_dur=0.6):
    """Intervalos de silencio [(inicio, fin), ...] según FFmpeg silencedetect."""
    p = subprocess.run(
        ["ffmpeg", "-i", str(ruta), "-af",
         f"silencedetect=noise={ruido_db}dB:d={min_dur}", "-f", "null", "-"],
        capture_output=True, text=True)
    inicios = [float(x) for x in
               re.findall(r"silence_start:\s*([\d.]+)", p.stderr)]
    fines = [float(x) for x in
             re.findall(r"silence_end:\s*([\d.]+)", p.stderr)]
    return list(zip(inicios, fines))


def intervalos_sin_pausas(palabras, inicio_clip, umbral=0.8, dejar=0.25):
    """Intervalos a conservar y palabras remapeadas sin pausas largas.

    Tiempos de entrada absolutos; intervalos y palabras de salida relativos
    al inicio del clip ya recortado.
    """
    if not palabras:
        return [], []
    intervalos, remapeadas = [], []
    seg_ini = palabras[0]["start"] - inicio_clip
    desplazamiento = 0.0
    anterior_fin = None
    for p in palabras:
        ini, fin = p["start"] - inicio_clip, p["end"] - inicio_clip
        if anterior_fin is not None and ini - anterior_fin > umbral:
            corte_ini = anterior_fin + dejar
            intervalos.append((round(seg_ini, 3), round(corte_ini, 3)))
            desplazamiento += (ini - corte_ini)
            seg_ini = ini
        remapeadas.append({"w": p["w"],
                           "start": round(ini - desplazamiento, 3),
                           "end": round(fin - desplazamiento, 3)})
        anterior_fin = fin
    intervalos.append((round(seg_ini, 3), round(anterior_fin, 3)))
    return intervalos, remapeadas
