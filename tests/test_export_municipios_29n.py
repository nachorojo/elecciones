"""El 29N a nivel municipal para la web, con los ficheros reales del simulacro (Bizkaia y Melilla)."""
import json
import shutil
from pathlib import Path

from pipeline import curiosidades_29n as C
from pipeline import export_municipios_29n as X

DATOS = Path(__file__).parent / "datos" / "simulacro"
WEB = Path(__file__).parent.parent / "web" / "data"


def test_export_municipios_29n(tmp_path):
    (tmp_path / "mun").mkdir()
    for f in ("mun/48.json", "mun/52.json", "partidos.json", "indice.json"):
        shutil.copy(WEB / f, tmp_path / f)
    res = X.construir(C.leer_envio(DATOS), tmp_path)
    X.guardar(res, tmp_path)
    bizkaia = json.loads((tmp_path / "mun" / "48.json").read_text(encoding="utf-8"))
    h = bizkaia["48001"]["h"]["2026"]                       # Abadiño, al 100 %
    assert h[:5] == [6117, 4028, 16, 38, 3974] and h[5][0] == ["0069", 1327] and len(h) == 6
    assert bizkaia["48020"]["h"]["2026"][6] == 95.62        # Bilbao, parcial: lleva el % escrutado
    assert "2023" in bizkaia["48001"]["h"]                  # no se pierde la historia
    assert bizkaia["48916"]["n"] == "Usansolo"              # municipio nuevo, sin historia
    partidos = json.loads((tmp_path / "partidos.json").read_text(encoding="utf-8"))
    assert partidos["2026"]["0069"][1] == "EH_BILDU" and "2023" in partidos
    assert ["48916", "Usansolo"] in json.loads((tmp_path / "indice.json").read_text(encoding="utf-8"))
    assert "52" not in res["provincias"]                    # Melilla, sin nada escrutado: no se toca
