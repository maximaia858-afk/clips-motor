"""Pruebas sin video real: ganchos, puntuación, subtítulos, registro."""
import tempfile
import unittest
from pathlib import Path

from clips_motor import (
    config,
    hooks,
    registry,
    report,
    score,
    silence,
    subtitles,
    transcribe,
)


def palabras_de(frases, seg_por_palabra=0.4):
    """Frases (texto) -> palabras con tiempos, pausa de 0.5 s entre frases."""
    palabras, t = [], 0.0
    for frase in frases:
        for w in frase.split():
            palabras.append({"w": w, "start": round(t, 2),
                             "end": round(t + seg_por_palabra, 2)})
            t += seg_por_palabra
        t += 0.5
    return palabras


RELLENO = "Hoy hablamos de cosas normales de la casa y del barrio tranquilo."
GANCHO = "¿Sabías que el 90 por ciento pierde dinero por este error secreto?"


class TestGanchos(unittest.TestCase):
    def test_detecta_categorias_es_en(self):
        self.assertIn("pregunta", hooks.detectar(GANCHO))
        self.assertIn("dato", hooks.detectar(GANCHO))
        self.assertIn("promesa", hooks.detectar("You will never believe this secret."))
        self.assertEqual(hooks.detectar(RELLENO), [])

    def test_candidatos_30_60_empiezan_en_gancho(self):
        frases = [RELLENO] * 3 + [GANCHO] + [RELLENO] * 12
        cands = hooks.candidatos(palabras_de(frases))
        self.assertTrue(cands)
        for c in cands:
            self.assertGreaterEqual(c["duracion"], 30)
            self.assertLessEqual(c["duracion"], 60)
            self.assertEqual(c["gancho"], GANCHO)

    def test_sin_gancho_no_hay_candidatos(self):
        self.assertEqual(hooks.candidatos(palabras_de([RELLENO] * 20)), [])


class TestPuntuacion(unittest.TestCase):
    def test_nota_con_desglose_y_motivos(self):
        frases = [GANCHO] + [RELLENO] * 10 + ["Por eso recuerda este dato."]
        c = hooks.candidatos(palabras_de(frases))[0]
        r = score.puntuar(c)
        self.assertEqual(set(r["desglose"]),
                         {"gancho", "claridad", "emocion", "dato_fuerte",
                          "cierre", "cta"})
        self.assertEqual(r["nota"], min(100, sum(r["desglose"].values())))
        self.assertGreater(r["desglose"]["gancho"], 0)
        self.assertGreater(r["desglose"]["dato_fuerte"], 0)
        self.assertTrue(r["motivos"])

    def test_gancho_fuerte_puntua_mas_que_debil(self):
        fuerte = hooks.candidatos(palabras_de(
            [GANCHO] + [RELLENO] * 12))[0]
        debil = hooks.candidatos(palabras_de(
            ["Pero hoy hablamos de la casa y del barrio con calma."] +
            [RELLENO] * 12))[0]
        self.assertGreater(score.puntuar(fuerte)["nota"],
                           score.puntuar(debil)["nota"])


class TestSubtitulos(unittest.TestCase):
    def test_ass_palabra_por_palabra_destacada(self):
        pals = palabras_de(["Hola mundo esto es una prueba corta."])
        ass = subtitles.generar_ass(pals, 0.0)
        dialogos = [x for x in ass.splitlines() if x.startswith("Dialogue:")]
        self.assertEqual(len(dialogos), len(pals))
        self.assertIn(r"{\c&H0000FFFF&", dialogos[0])
        self.assertIn("PlayResX: 1080", ass)

    def test_tiempos_relativos_al_clip(self):
        pals = [{"w": "Hola", "start": 65.0, "end": 65.4}]
        self.assertIn("0:00:05.00", subtitles.generar_ass(pals, 60.0))


class TestRegistro(unittest.TestCase):
    def test_hash_y_anti_duplicados(self):
        with tempfile.TemporaryDirectory() as tmp:
            v = Path(tmp) / "v.mp4"
            v.write_bytes(b"video propio de ejemplo")
            reg = registry.Registro(Path(tmp) / "registro.json")
            h = registry.hash_archivo(v)
            self.assertFalse(reg.ya_procesado(h))
            reg.registrar(h, {"video": "v.mp4"})
            reg2 = registry.Registro(Path(tmp) / "registro.json")
            self.assertTrue(reg2.ya_procesado(h))

    def test_sin_solape_elige_mejores(self):
        cands = [{"inicio": 0, "fin": 40, "nota": 90},
                 {"inicio": 10, "fin": 50, "nota": 80},
                 {"inicio": 60, "fin": 100, "nota": 70}]
        elegidos = registry.sin_solape(cands, 5)
        self.assertEqual([c["nota"] for c in elegidos], [90, 70])


if __name__ == "__main__":
    unittest.main()


class TestV2(unittest.TestCase):
    def test_candidatos_hasta_90_configurables(self):
        frases = [GANCHO] + [RELLENO] * 30
        cands = hooks.candidatos(palabras_de(frases), min_dur=60, max_dur=90)
        self.assertTrue(cands)
        self.assertTrue(all(60 <= c["duracion"] <= 90 for c in cands))

    def test_cta_video_largo_puntua(self):
        frases = [GANCHO, "Entra a ver el video largo completo y comenta."] \
            + [RELLENO] * 10
        c = hooks.candidatos(palabras_de(frases))[0]
        self.assertEqual(score.puntuar(c)["desglose"]["cta"], 10)

    def test_estilos_subtitulos(self):
        pals = palabras_de(["Hola mundo esto es una prueba corta."])
        for estilo in ("clasico", "neon", "minimalista"):
            self.assertIn("Dialogue:", subtitles.generar_ass(pals, 0, estilo=estilo))
        with self.assertRaises(ValueError):
            subtitles.generar_ass(pals, 0, estilo="inventado")

    def test_recorte_pausas_remapea(self):
        pals = [{"w": "Hola", "start": 10.0, "end": 10.4},
                {"w": "mundo", "start": 13.0, "end": 13.4}]
        intervalos, remapeadas = silence.intervalos_sin_pausas(pals, 10.0)
        self.assertEqual(len(intervalos), 2)
        self.assertLess(remapeadas[1]["start"], 1.0)

    def test_config_valida_y_rechaza(self):
        cfg = config.cargar(clips=3, max_dur=90)
        self.assertEqual(cfg["clips"], 3)
        with self.assertRaises(config.ErrorConfig):
            config.cargar(max_dur=120)
        with self.assertRaises(config.ErrorConfig):
            config.cargar(estilo_subtitulos="inventado")

    def test_hashtags_y_cache(self):
        tags = report.hashtags("Trucos de IA y productividad", "dinero")
        self.assertIn("#Productividad", tags)
        self.assertIn("#videoLargo", tags)
        self.assertEqual(transcribe.clave_cache("abcdef0123456789zz",
                                                "tiny", "es"),
                         "abcdef0123456789-tiny-es.json")
