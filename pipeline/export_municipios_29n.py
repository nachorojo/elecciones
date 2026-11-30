"""Añade el 29N (recuento PROVISIONAL de Interior) al nivel municipal de la web: web/data/mun/NN.json y partidos.json.

    python -m pipeline.export_municipios_29n [CARPETA_DEL_ENVIO] [--web CARPETA]

Sin carpeta, usa el último envío de ..\\datos\\29n_envios con ficheros de municipios. Pensado para lanzarlo UNA vez, con
el recuento terminado y la captura parada; se puede repetir (sustituye la entrada «2026» de cada municipio).
Después: git add web/data/mun web/data/partidos.json web/data/indice.json, commit y push.

Mismo formato que `export_municipios` (ficheros definitivos): "2026": [censo, votantes, blancos, nulos, candidaturas,
[[código, votos], ...]], con las candidaturas de >= 1,5 % de los válidos (máximo 8). Diferencias:
  - Los códigos son los de la API de la noche electoral (4 dígitos), no los del fichero 03 definitivo.
  - La familia es el espacio del 29N (`escrutinio_29n.espacio_api`), clasificación provisional.
  - Si el municipio no está escrutado al 100 %, el censo guardado es el ESCRUTADO (para que la participación tenga
    sentido) y se añade un séptimo valor con el % escrutado. Los municipios sin nada escrutado no se tocan.
  - Sin voto exterior (CERA), como el resto del nivel municipal.
Cuando Interior publique los ficheros definitivos, `export_municipios` debe sustituir a esto.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import curiosidades_29n as C
from . import escrutinio_29n as E
from .export_municipios import MAX_PARTIDOS, UMBRAL_PARTIDO

ELECCION = "2026"


def construir(registros: list[dict], web: Path) -> dict:
    por_prov: dict[str, dict] = {}
    partidos: dict[str, list] = {}
    nuevos, completos, parciales = [], 0, 0
    for r in registros:
        if r["distrito"] != "99" or not r["censo_escrutado"] > 0:
            continue
        prov = por_prov.get(r["prov"])
        if prov is None:
            f = web / "mun" / f"{r['prov']}.json"
            prov = por_prov[r["prov"]] = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        cand = sum(p["v"] for p in r["partidos"])
        validos = cand + r["blancos"]
        top = [p for p in sorted(r["partidos"], key=lambda p: -p["v"]) if p["v"] > 0 and p["v"] >= UMBRAL_PARTIDO * validos]
        top = top[:MAX_PARTIDOS]
        for p in top:
            partidos.setdefault(p["c"], [p["s"].strip(), E.espacio_api(p["c"], p["s"])])
        entero = r["censo_escrutado"] >= r["censo"]
        h = [r["censo"] if entero else r["censo_escrutado"], r["votantes"], r["blancos"], r["nulos"], cand,
             [[p["c"], p["v"]] for p in top]]
        if entero:
            completos += 1
        else:
            parciales += 1
            h.append(round(r["pct_escrutado"], 2))
        m = prov.get(r["id"])
        if m is None:                                    # municipio sin historia (Usansolo, 48916)
            m = prov[r["id"]] = {"n": C._bonito(r["nombre"]), "h": {}}
            nuevos.append([r["id"], m["n"]])
        m["h"][ELECCION] = h
    return {"provincias": por_prov, "partidos": partidos, "nuevos": nuevos, "completos": completos, "parciales": parciales}


def guardar(res: dict, web: Path) -> None:
    def escribir(f: Path, dato) -> None:
        f.write_text(json.dumps(dato, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    for cod, prov in res["provincias"].items():
        escribir(web / "mun" / f"{cod}.json", prov)
    f = web / "partidos.json"
    todos = json.loads(f.read_text(encoding="utf-8"))
    todos[ELECCION] = dict(sorted(res["partidos"].items()))
    escribir(f, todos)
    f = web / "indice.json"
    if res["nuevos"] and f.exists():
        indice = json.loads(f.read_text(encoding="utf-8"))
        ya = {i[0] for i in indice}
        escribir(f, sorted(indice + [n for n in res["nuevos"] if n[0] not in ya]))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("carpeta", nargs="?", type=Path)
    ap.add_argument("--web", type=Path, default=C.WEB, help="carpeta de datos de la web (por defecto, web/data)")
    a = ap.parse_args()
    carpeta = a.carpeta or C.ultimo_envio()
    registros = C.leer_envio(carpeta)
    if not registros:
        raise SystemExit(f"No hay ficheros de municipios en {carpeta}")
    res = construir(registros, a.web)
    guardar(res, a.web)
    print(f"{carpeta.name}: {res['completos']} municipios al 100 % y {res['parciales']} con recuento parcial, en "
          f"{len(res['provincias'])} provincias; {len(res['partidos'])} candidaturas.")
    if res["nuevos"]:
        print("  municipios sin historia añadidos:", ", ".join(f"{n} ({i})" for i, n in res["nuevos"]))
    otros = sorted(s for s, f in res["partidos"].values() if f == "OTROS")
    if otros:
        print("  clasificadas como OTROS (revisar):", ", ".join(otros))
    print("  Falta subirlo: git add web/data/mun web/data/partidos.json web/data/indice.json; git commit; git push")


if __name__ == "__main__":
    main()
