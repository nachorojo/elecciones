"""Resultados por sección a partir de ficheros por mesa FABRICADOS según el manual (los reales están en el PC)."""
import gzip

from pipeline import escrutinio_29n as E
from pipeline import export_secciones_29n as X


def _mesa(sec, mesa, censo, votantes, pp, psoe, escrutado=None):
    return {"fecha": "2611292330", "ccaa": "12", "prov": "28", "circ": "9", "mun": "079", "distrito": "01", "seccion": sec,
            "mesa": mesa, "nombre": f"MADRID 01-{sec}-{mesa}", "mesas": 1, "censo": censo,
            "censo_escrutado": censo if escrutado is None else escrutado, "pct_escrutado": 100, "votantes": votantes,
            "pct_votantes": 0, "abstencion": censo - votantes, "blancos": 4, "nulos": 6,
            "partidos": [{"c": "0007", "s": "PP", "v": pp}, {"c": "0001", "s": "PSOE", "v": psoe}, {"c": "0999", "s": "MINI", "v": 1}]}


def test_suma_mesas_por_seccion(tmp_path):
    f = tmp_path / "escrutinio_congreso_28.csv.gz"
    texto = E.escribir_municipios([_mesa("004", "A", 800, 560, 250, 299), _mesa("004", "B", 700, 500, 300, 189),
                                   _mesa("005", "U", 900, 0, 0, 0, escrutado=0)])
    f.write_bytes(gzip.compress(texto.encode("latin-1")))
    sec = X.leer_provincia(f)
    assert set(sec) == {"2807901004", "2807901005"} and sec["2807901004"]["mesas"] == 2
    d = X.provincia(sec, {"2807901004": (1450, [40.0, 30.0, None]), "2807901005": (300, [50.0, None, None])})
    censo, votantes, validos, filas, antes, mesas = d["s"]["2807901004"]
    assert (censo, votantes, validos, mesas) == (1500, 1060, 250 + 299 + 300 + 189 + 2 + 8, 2)
    assert [(d["p"][i], v) for i, v in filas] == [(["PP", "PP"], 550), (["PSOE", "PSOE"], 488)]      # MINI no llega al 1,5 %
    assert antes == [40.0, 30.0, None]
    otra = d["s"]["2807901005"]
    assert otra[4] == [None, None, None] and otra[6] == 0        # el censo ha cambiado demasiado; sin escrutar
