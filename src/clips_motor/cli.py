"""CLI: procesar un video propio o una carpeta completa.

Regla madre: sin --propio (declaración de video propio o con licencia
clara) el motor rechaza el video y lo reporta. No opera cuentas ni sube nada.
"""
import argparse
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import (
    config,
    cut,
    hooks,
    probe,
    registry,
    report,
    score,
    silence,
    subtitles,
    transcribe,
    verify,
)


def _slug(texto):
    return re.sub(r"[^a-z0-9]+", "-", texto.lower()).strip("-")[:40] or "clip"


def procesar_video(ruta, salida, cfg, transcripcion=None):
    t0 = time.time()
    info = probe.inspeccionar(ruta)
    if info["duracion"] < cfg["min_dur"] + 5:
        raise probe.ErrorEntrada(
            f"Video demasiado corto ({info['duracion']:.0f} s): un clip "
            f"necesita {cfg['min_dur']:.0f}-{cfg['max_dur']:.0f} s con gancho. "
            "Aviso, no se inventan clips.")
    probe.verificar_voz(ruta, info)

    huella = registry.hash_archivo(ruta)
    cache_dir = Path(salida) / ".cache-transcripcion" if cfg["cache"] else None
    t = time.time()
    palabras = transcribe.transcribir(
        ruta, cfg["modelo"], cfg["idioma"], transcripcion,
        cache_dir=cache_dir, huella=huella)
    t_transcripcion = round(time.time() - t, 1)

    cands = hooks.candidatos(palabras, cfg["min_dur"], cfg["max_dur"])
    if not cands:
        raise probe.ErrorEntrada(
            f"Sin candidatos: ninguna frase gancho con "
            f"{cfg['min_dur']:.0f}-{cfg['max_dur']:.0f} s detrás. "
            "Aviso, no se inventan clips.")
    for c in cands:
        c.update(score.puntuar(c))
    elegidos = registry.sin_solape(cands, cfg["clips"])

    carpeta = Path(salida) / Path(ruta).stem
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / "transcripcion.json").write_text(
        json.dumps({"palabras": palabras}, ensure_ascii=False, indent=2),
        encoding="utf-8")

    t = time.time()
    clips = []
    for i, c in enumerate(elegidos, 1):
        nombre = f"clip-{i:02d}-{_slug(c['gancho'])}.mp4"
        palabras_clip, intervalos = c["palabras"], None
        dur_esperada = c["duracion"]
        if cfg["recortar_pausas"]:
            intervalos, remapeadas = silence.intervalos_sin_pausas(
                c["palabras"], c["inicio"])
            if len(intervalos) > 1:
                # Palabras remapeadas: tiempos ya relativos al clip recortado
                palabras_clip = [{**p, "start": p["start"] + c["inicio"],
                                  "end": p["end"] + c["inicio"]}
                                 for p in remapeadas]
                dur_esperada = sum(b - a for a, b in intervalos)
            else:
                intervalos = None
        ass = carpeta / f"clip-{i:02d}.ass"
        ass.write_text(subtitles.generar_ass(
            palabras_clip, c["inicio"], estilo=cfg["estilo_subtitulos"]),
            encoding="utf-8")
        cut.cortar(ruta, c["inicio"], c["fin"], ass, carpeta / nombre,
                   intervalos=intervalos)
        verif = verify.verificar_clip(carpeta / nombre, dur_esperada)
        miniatura = None
        if cfg["miniaturas"]:
            miniatura = f"clip-{i:02d}.jpg"
            cut.miniatura(carpeta / nombre, carpeta / miniatura)
        clips.append({**{k: c[k] for k in
                         ("inicio", "fin", "duracion", "gancho", "nota",
                          "desglose", "motivos", "texto")},
                      "archivo": nombre, "miniatura": miniatura,
                      "verificacion": verif})
    tiempos = {"transcripcion": t_transcripcion,
               "corte": round(time.time() - t, 1),
               "total": round(time.time() - t0, 1)}
    datos = report.escribir(carpeta, ruta, info, clips, tiempos)
    return carpeta, datos


def _parser():
    ap = argparse.ArgumentParser(
        prog="clips-motor",
        description="De un video largo propio a clips verticales 1080x1920 "
                    "con subtítulos palabra por palabra. Solo videos propios "
                    "o con licencia clara (--propio obligatorio).",
        epilog="Ejemplos:\n"
               "  clips-motor procesar mi-largo.mp4 --propio --salida salida/\n"
               "  clips-motor procesar largo.mp4 --propio --max-dur 90 "
               "--estilo neon --recortar-pausas\n"
               "  clips-motor carpeta largos/ --propio --paralelo 2\n"
               "  clips-motor procesar largo.mp4 --propio --config motor.json",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="comando", required=True)
    for nombre, ayuda in (("procesar", "un solo video"),
                          ("carpeta", "tanda completa sin reprocesar")):
        p = sub.add_parser(nombre, help=ayuda)
        p.add_argument("entrada", help="video MP4/MOV o carpeta de videos")
        p.add_argument("--propio", action="store_true",
                       help="declaro que el video es propio o con licencia clara")
        p.add_argument("--salida", default="salida",
                       help="carpeta de salida (defecto: salida)")
        p.add_argument("--config", default=None,
                       help="archivo JSON de configuración")
        p.add_argument("--clips", type=int, default=None,
                       help="máximo de clips, 1-10 (defecto: 5)")
        p.add_argument("--modelo", default=None,
                       help="modelo Whisper local: tiny, base, small…")
        p.add_argument("--idioma", default=None,
                       help="idioma de la transcripción, ej. es")
        p.add_argument("--min-dur", type=float, default=None,
                       help="duración mínima del clip en s (defecto: 30)")
        p.add_argument("--max-dur", type=float, default=None,
                       help="duración máxima del clip en s, hasta 90 "
                            "(defecto: 60)")
        p.add_argument("--estilo", dest="estilo_subtitulos", default=None,
                       choices=config.ESTILOS,
                       help="estilo de subtítulos")
        p.add_argument("--recortar-pausas", action="store_true", default=None,
                       help="acorta pausas largas entre palabras")
        p.add_argument("--paralelo", type=int, default=None,
                       help="videos en paralelo en modo carpeta (1-8)")
        p.add_argument("--sin-cache", dest="cache", action="store_false",
                       default=None, help="no usar caché de transcripción")
        p.add_argument("--sin-miniaturas", dest="miniaturas",
                       action="store_false", default=None,
                       help="no generar portadas JPG por clip")
        p.add_argument("--transcripcion", default=None,
                       help="JSON de transcripción ya hecha, palabra por palabra")
    return ap


def main(argv=None):
    a = _parser().parse_args(argv)
    if not a.propio:
        print("RECHAZADO: solo se procesan videos propios o con licencia "
              "clara. Si es tuyo, repite con --propio.", file=sys.stderr)
        return 2
    try:
        cfg = config.cargar(
            a.config, clips=a.clips, modelo=a.modelo, idioma=a.idioma,
            min_dur=a.min_dur, max_dur=a.max_dur,
            estilo_subtitulos=a.estilo_subtitulos,
            recortar_pausas=a.recortar_pausas, paralelo=a.paralelo,
            cache=a.cache, miniaturas=a.miniaturas)
    except config.ErrorConfig as e:
        print(f"AVISO: {e}", file=sys.stderr)
        return 1

    errores = (probe.ErrorEntrada, transcribe.ErrorTranscripcion,
               cut.ErrorCorte, verify.ErrorVerificacion)
    if a.comando == "procesar":
        try:
            carpeta, datos = procesar_video(
                a.entrada, a.salida, cfg, a.transcripcion)
        except errores as e:
            print(f"AVISO: {e}", file=sys.stderr)
            return 1
        for c in datos["clips"]:
            print(f"{c['archivo']}  nota {c['nota']}/100  "
                  f"{c['inicio']:.0f}-{c['fin']:.0f}s  «{c['gancho']}»")
        print(f"Reporte: {carpeta}/reporte.md y reporte.html  "
              f"tiempos: {datos['tiempos_seg']}")
        return 0

    # carpeta: tanda completa, sin reprocesar; paralelo seguro porque cada
    # video escribe en su propia carpeta y el registro se guarda al final.
    reg = registry.Registro(Path(a.salida) / "registro.json")
    videos = sorted(p for p in Path(a.entrada).iterdir()
                    if p.suffix.lower() in (".mp4", ".mov"))
    if not videos:
        print("AVISO: no hay videos MP4/MOV en la carpeta.", file=sys.stderr)
        return 1
    pendientes = []
    for v in videos:
        huella = registry.hash_archivo(v)
        if reg.ya_procesado(huella):
            print(f"{v.name}: ya procesado, se salta.")
        else:
            pendientes.append((v, huella))

    def trabajo(par):
        v, huella = par
        try:
            carpeta, datos = procesar_video(v, a.salida, cfg, a.transcripcion)
            return v, huella, carpeta, datos, None
        except errores as e:
            return v, huella, None, None, e

    with ThreadPoolExecutor(max_workers=cfg["paralelo"]) as ex:
        for v, huella, carpeta, datos, error in ex.map(trabajo, pendientes):
            if error is not None:
                print(f"{v.name}: AVISO {error}", file=sys.stderr)
                continue
            reg.registrar(huella, {"video": v.name, "carpeta": str(carpeta),
                                   "clips": len(datos["clips"])})
            print(f"{v.name}: {len(datos['clips'])} clips en {carpeta}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
