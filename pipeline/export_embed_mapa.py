"""Datos compactos para el mapa municipal incrustable (web/embed/mapa.html): una sola convocatoria y geometría ligera.

    python -m pipeline.export_embed_mapa

Lee lo que ya está en la web (web/data/mun/NN.json con la entrada «2026», partidos.json, municipios.geojson y los
nombres de provincia de vivo_29n.json) y escribe en web/embed/datos/:

  mapa_29n.json   {"fecha", "escrutado", "provincias": {cod: nombre}, "partidos": [[nombre, familia], ...],
                   "mun": {id: [nombre, electores, votantes, válidos, [[índice de partido, votos], ...],
                                [% PP 2023, % PSOE 2023, % Vox 2023], % escrutado si no es 100]}}
                  Hasta 6 candidaturas por municipio (las de >= 1,5 % de los válidos). Los porcentajes de 2023 son
                  sobre votos válidos; PP incluye UPN (en 2026 concurren juntos); null si no hay dato comparable.
  mapa_geo.json   {"q": cuantización, "f": [[id, [polígono, ...]], ...]}; cada polígono es una lista de anillos y cada
                  anillo una lista plana de enteros: primer punto en grados × q y el resto como diferencias.
                  Cuantizar no rompe las fronteras compartidas (el mismo vértice se redondea igual en los dos lados).

No necesita los ficheros de Interior ni shapely: se puede ejecutar en la nube.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import config as C

WEB = C.REPO / "web" / "data"
SALIDA = C.REPO / "web" / "embed" / "datos"
Q = 2000                      # 0,0005 grados (unos 50 m); la cartografía está simplificada a 0,003
MAX = 6
NOMBRE = {"PP": "PP", "PSOE": "PSOE", "VOX": "Vox", "FA": "Frente Amplio", "PODEMOS": "Podemos", "SALF": "Se Acabó la Fiesta",
          "ERC": "ERC", "JUNTS": "Junts", "EH_BILDU": "EH Bildu", "PNV": "PNV", "BNG": "BNG", "CC": "Coalición Canaria",
          "COMPROMIS": "Compromís", "NC": "NC-Podemos-IU-Sumar", "ADELANTE": "Adelante Andalucía",
          "TERUEL_EXISTE": "Teruel Existe", "GBAI": "Geroa Bai"}
ANTES = (("PP", "UPN"), ("PSOE",), ("VOX",))          # familias de 2023 con las que se compara PP, PSOE y Vox


def datos(el: str = "2026") -> dict:
    partidos = json.loads((WEB / "partidos.json").read_text(encoding="utf-8"))
    vivo = json.loads((WEB / "vivo_29n.json").read_text(encoding="utf-8"))
    tabla: list[list[str]] = []
    indice: dict[tuple[str, str], int] = {}
    mun = {}
    for f in sorted((WEB / "mun").glob("*.json")):
        for mid, m in json.loads(f.read_text(encoding="utf-8")).items():
            h = m["h"].get(el)
            if not h:
                continue
            filas = []
            for cod, votos in h[5][:MAX]:
                siglas, fam = partidos[el].get(cod, [cod, "OTROS"])
                clave = (NOMBRE.get(fam, siglas), fam)       # las candidaturas de un mismo espacio comparten fila
                if clave not in indice:
                    indice[clave] = len(tabla)
                    tabla.append(list(clave))
                filas.append([indice[clave], votos])
            h23, antes = m["h"].get("2023"), [None, None, None]
            if h23 and h23[4] + h23[2] > 0:
                val = h23[4] + h23[2]
                for k, fams in enumerate(ANTES):
                    v = sum(n for cod, n in h23[5] if partidos["2023"].get(cod, ["", ""])[1] in fams)
                    antes[k] = round(100 * v / val, 1) if v else None
            fila = [m["n"], h[0], h[1], h[4] + h[2], filas, antes]
            if len(h) > 6:
                fila.append(h[6])
            mun[mid] = fila
    return {"fecha": vivo.get("fecha", ""), "escrutado": vivo["nacional"]["escrutado"],
            "provincias": {k: p["nombre"] for k, p in vivo["provincias"].items()}, "partidos": tabla, "mun": mun}


def _anillo(coords: list, q: int = Q) -> list[int]:
    out: list[int] = []
    px = py = 0
    for i, (x, y) in enumerate(coords):
        qx, qy = round(x * q), round(y * q)
        if i and qx == px and qy == py:
            continue
        out += [qx - px, qy - py] if i else [qx, qy]
        px, py = qx, qy
    return out


def geometria() -> dict:
    geo = json.loads((WEB / "municipios.geojson").read_text(encoding="utf-8"))
    out = []
    for f in geo["features"]:
        g = f["geometry"]
        pols = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        cod = [[a for a in (_anillo(r) for r in pol) if len(a) >= 8] for pol in pols]      # anillos con 4 puntos o más
        out.append([f["properties"]["id"], [p for p in cod if p]])
    return {"q": Q, "f": out}


def geometria_secciones(descarga: Path, salida: Path = SALIDA / "sec" / "g", q: int = 10000) -> dict:
    """Cartografía de secciones de 2026 por provincia, en el mismo formato compacto: web/embed/datos/sec/g/NN.json.

    `descarga`: carpeta con las páginas de `export_mapa.descargar_secciones(2026, carpeta)` (GeoServer del INE; se puede
    bajar desde la nube). Simplifica cada provincia como cobertura (necesita shapely) y cuantiza a 0,0001 grados."""
    import tempfile

    from . import export_mapa as M
    with tempfile.TemporaryDirectory() as tmp:
        res = M.construir_secciones(descarga, 2026, salida=Path(tmp))
        salida.mkdir(parents=True, exist_ok=True)
        peso = 0
        for f in sorted((Path(tmp) / "2026").glob("*.geojson")):
            out = []
            for ft in json.loads(f.read_text(encoding="utf-8"))["features"]:
                g = ft["geometry"]
                pols = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]] if g["type"] == "Polygon" else []
                cod = [[a for a in (_anillo(r, q) for r in pol) if len(a) >= 8] for pol in pols]
                cod = [p for p in cod if p]
                if cod:
                    out.append([ft["properties"]["s"], cod])
            d = salida / f"{f.stem}.json"
            d.write_text(json.dumps({"q": q, "f": out}, separators=(",", ":")), encoding="utf-8")
            peso += d.stat().st_size
    return res | {"bytes_compacto": peso}


def main() -> None:
    SALIDA.mkdir(parents=True, exist_ok=True)
    d, g = datos(), geometria()
    for nombre, dato in (("mapa_29n.json", d), ("mapa_geo.json", g)):
        f = SALIDA / nombre
        f.write_text(json.dumps(dato, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"{f.relative_to(C.REPO)}: {f.stat().st_size // 1024} KB")
    sin = len(g["f"]) - sum(1 for i, _ in g["f"] if i in d["mun"])
    print(f"{len(d['mun'])} municipios con resultado, {len(g['f'])} polígonos ({sin} sin resultado), {len(d['partidos'])} candidaturas.")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == "--secciones":        # python -m pipeline.export_embed_mapa --secciones CARPETA
        print(geometria_secciones(Path(sys.argv[2])))
    else:
        main()
