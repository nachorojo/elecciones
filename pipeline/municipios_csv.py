"""Resultados del 29N por municipio, en CSV para Excel, a partir de los ficheros municipales de un envío de Interior.

    python -m pipeline.municipios_csv [CARPETA_DEL_ENVIO] [--salida CARPETA]

Sin carpeta, usa el último envío de ..\\datos\\29n_envios que tenga ficheros de municipios. Solo LEE: se puede lanzar
en otra ventana con la captura en marcha. Escribe dos ficheros (separador «;», decimales con coma, UTF-8 con BOM):

  municipios_29n_envio<N>.csv              una fila por municipio: censo, % escrutado, participación, ganador, segundo,
                                           y votos y % de cada espacio (PP, PSOE, Vox…), con la participación y el
                                           ganador de 2023 al lado.
  municipios_29n_envio<N>_candidaturas.csv una fila por municipio y candidatura, con las siglas tal cual las da Interior.

También incluye los distritos de las siete grandes ciudades (columna `distrito` distinta de vacío).
Los porcentajes de candidatura son sobre votos válidos (candidaturas + blancos). Sin voto exterior (CERA).
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from . import curiosidades_29n as C
from . import escrutinio_29n as E

ESPACIOS = ["PP", "PSOE", "VOX", "FA", "PODEMOS", "SALF", "ADELANTE", "COMPROMIS", "NC", "ERC", "JUNTS", "EH_BILDU", "PNV",
            "BNG", "CC", "GBAI", "TERUEL_EXISTE"]


def _dec(x: float | None, d: int = 2) -> str:
    return "" if x is None else f"{x:.{d}f}".replace(".", ",")


def tablas(registros: list[dict]) -> tuple[list[dict], list[dict]]:
    try:
        nombres, hist = C._historia()
    except Exception:                          # sin los datos de 2023 se escribe igual, sin esas columnas
        nombres, hist = {}, {}
    try:
        provs = {k: v["nombre"] for k, v in json.loads(E.VIVO.read_text(encoding="utf-8"))["provincias"].items()}
    except Exception:
        provs = {}
    ancho, largo = [], []
    for r in sorted(registros, key=lambda r: (r["id"], r["distrito"] != "99", r["distrito"])):
        es_mun = r["distrito"] == "99"
        cand = sum(p["v"] for p in r["partidos"])
        validos = cand + r["blancos"]
        orden = sorted((p for p in r["partidos"] if p["v"] > 0), key=lambda p: -p["v"])
        por: dict[str, int] = {}
        for p in orden:
            k = E.espacio_api(p["c"], p["s"])
            por[k] = por.get(k, 0) + p["v"]
        h = hist.get(r["id"], {}).get("2023") if es_mun else None
        fila = {"municipio_id": r["id"], "provincia": provs.get(r["prov"], r["prov"]),
                "municipio": nombres.get(r["id"]) or C._bonito(r["nombre"]) if es_mun else nombres.get(r["id"], ""),
                "distrito": "" if es_mun else C._bonito(r["nombre"]), "mesas": r["mesas"], "censo": r["censo"],
                "pct_escrutado": _dec(r["pct_escrutado"]), "votantes": r["votantes"],
                "participacion_pct": _dec(100 * r["votantes"] / r["censo_escrutado"] if r["censo_escrutado"] else None),
                "participacion_2023_pct": _dec(100 * h["votantes"] / h["censo"] if h and h["censo"] else None),
                "blancos": r["blancos"], "nulos": r["nulos"], "votos_validos": validos}
        for n, etiqueta in ((0, "ganador"), (1, "segundo"), (2, "tercero")):
            p = orden[n] if n < len(orden) else None
            fila |= {etiqueta: p["s"].strip() if p else "", etiqueta + "_votos": p["v"] if p else "",
                     etiqueta + "_pct": _dec(100 * p["v"] / validos if p and validos else None)}
        fila["ganador_2023"] = (h or {}).get("gana") or ""
        for k in ESPACIOS:
            fila[k + "_votos"] = por.get(k, 0)
            fila[k + "_pct"] = _dec(100 * por.get(k, 0) / validos if validos else None)
        fila["otras_votos"] = cand - sum(por.get(k, 0) for k in ESPACIOS)
        ancho.append(fila)
        for p in orden:
            largo.append({"municipio_id": r["id"], "provincia": fila["provincia"], "municipio": fila["municipio"],
                          "distrito": fila["distrito"], "pct_escrutado": fila["pct_escrutado"], "codigo": p["c"],
                          "siglas": p["s"].strip(), "espacio": E.espacio_api(p["c"], p["s"]), "votos": p["v"],
                          "pct_validos": _dec(100 * p["v"] / validos if validos else None)})
    return ancho, largo


def escribir(filas: list[dict], destino: Path) -> Path:
    with open(destino, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]), delimiter=";")
        w.writeheader()
        w.writerows(filas)
    return destino


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("carpeta", nargs="?", type=Path)
    ap.add_argument("--salida", type=Path)
    a = ap.parse_args()
    carpeta = a.carpeta or C.ultimo_envio()
    registros = C.leer_envio(carpeta)
    if not registros:
        raise SystemExit(f"No hay ficheros de municipios en {carpeta}")
    ancho, largo = tablas(registros)
    envio = carpeta.name.split("_")[1] if carpeta.name.startswith("envio_") else carpeta.name
    salida = a.salida or carpeta.parent
    salida.mkdir(parents=True, exist_ok=True)
    f1 = escribir(ancho, salida / f"municipios_29n_envio{envio}.csv")
    f2 = escribir(largo, salida / f"municipios_29n_envio{envio}_candidaturas.csv")
    mun = [f for f in ancho if not f["distrito"]]
    completos = sum(1 for f in mun if f["pct_escrutado"] == "100,00")
    print(f"Envío {envio}: {len(mun)} municipios ({completos} al 100 %) y {len(ancho) - len(mun)} distritos.")
    print(f"  {f1}\n  {f2}")


if __name__ == "__main__":
    main()
