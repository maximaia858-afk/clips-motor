"""Configuración del motor: valores por defecto + archivo JSON opcional."""
import json
from pathlib import Path

DEFECTO = {
    "clips": 5,
    "modelo": "tiny",
    "idioma": None,
    "min_dur": 30.0,
    "max_dur": 60.0,
    "estilo_subtitulos": "clasico",
    "recortar_pausas": False,
    "paralelo": 1,
    "cache": True,
    "miniaturas": True,
}

ESTILOS = ("clasico", "neon", "minimalista")


class ErrorConfig(Exception):
    pass


def cargar(ruta=None, **sobreescribir):
    """Mezcla defecto < archivo JSON < argumentos explícitos (no None)."""
    cfg = dict(DEFECTO)
    if ruta:
        try:
            datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            raise ErrorConfig(f"No se pudo leer la configuración {ruta}: {e}")
        if not isinstance(datos, dict):
            raise ErrorConfig("La configuración debe ser un objeto JSON.")
        desconocidas = set(datos) - set(DEFECTO)
        if desconocidas:
            raise ErrorConfig(
                "Claves de configuración desconocidas: "
                + ", ".join(sorted(desconocidas)))
        cfg.update(datos)
    cfg.update({k: v for k, v in sobreescribir.items() if v is not None})
    validar(cfg)
    return cfg


def validar(cfg):
    if not (1 <= int(cfg["clips"]) <= 10):
        raise ErrorConfig("--clips debe estar entre 1 y 10.")
    if not (10 <= float(cfg["min_dur"]) < float(cfg["max_dur"]) <= 90):
        raise ErrorConfig(
            "Duración de clip inválida: se necesita 10 <= min < max <= 90 s.")
    if cfg["estilo_subtitulos"] not in ESTILOS:
        raise ErrorConfig(
            f"Estilo de subtítulos inválido; usa uno de: {', '.join(ESTILOS)}.")
    if not (1 <= int(cfg["paralelo"]) <= 8):
        raise ErrorConfig("--paralelo debe estar entre 1 y 8.")
    return cfg
