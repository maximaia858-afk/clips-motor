"""Registro anti-duplicados: ningún video dos veces, ningún fragmento repetido."""
import hashlib
import json
from pathlib import Path


def hash_archivo(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


class Registro:
    def __init__(self, ruta):
        self.ruta = Path(ruta)
        self.datos = {}
        if self.ruta.exists():
            self.datos = json.loads(self.ruta.read_text(encoding="utf-8"))

    def ya_procesado(self, huella):
        return huella in self.datos

    def registrar(self, huella, info):
        self.datos[huella] = info
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        self.ruta.write_text(json.dumps(self.datos, ensure_ascii=False, indent=2),
                             encoding="utf-8")


def sin_solape(candidatos, maximo):
    """Greedy por nota: elige los mejores sin que se pisen entre sí."""
    elegidos = []
    for c in sorted(candidatos, key=lambda x: -x["nota"]):
        if any(c["inicio"] < e["fin"] and e["inicio"] < c["fin"]
               for e in elegidos):
            continue
        elegidos.append(c)
        if len(elegidos) >= maximo:
            break
    return sorted(elegidos, key=lambda x: x["inicio"])
