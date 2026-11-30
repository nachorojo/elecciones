"""Resultados del 29N por sección censal para el mapa incrustable, a partir de los ficheros POR MESA de Interior.

    python -m pipeline.export_secciones_29n [CARPETA_DE_MESAS]

Sin carpeta, usa la última ..\\datos\\29n_envios\\mesas_* que tenga ficheros `escrutinio_congreso_NN.csv.gz` (los que
baja `captura_29n --mesas` al terminar el recuento provisional). Suma las mesas de cada sección y escribe, por
provincia, web/embed/datos/sec/NN.json:

  {"p": [[nombre, familia], ...],
   "s": {sección (10 dígitos, el CUSEC del INE): [electores, votantes, válidos, [[índice de partido, votos], ...],
                                                  [% PP 2023, % PSOE 2023, % Vox 2023], mesas, % escrutado si no es 100]}}

Hasta 6 candidaturas por sección (las de >= 1,5 % de los válidos). La comparación con 2023 sale de web/data/sec/NN.json
y solo se da si la sección existía con el mismo código y su censo no ha cambiado más de un 25 % (el mismo código puede
ser otro territorio: problema 7 de CLAUDE.md); además, ese fichero solo guarda las tres primeras candidaturas de 2023,
así que un partido que entonces fue cuarto queda sin comparación. PP incluye UPN.

Al final compara la suma de todas las mesas con el total nacional del recuento (web/data/vivo_29n.json): si no cuadra,
el lector de mesas no está interpretando bien el fichero y NO hay que publicar.
"""
from __future__ import annotations

import argparse
import gzip
import json
from pathlib import Path

from . import config as C
from . import escrutinio_29n as E
from .export_embed_mapa import ANTES, MAX, NOMBRE

ENVIOS = C.REPO.parent / "datos" / "29n_envios"
WEB = C.REPO / "web" / "data"
SALIDA = C.REPO / "web" / "embed" / "datos" / "sec"
UMBRAL = 0.015


def ultima_carpeta(raiz: Path = ENVIOS) -> Path:
    cand = [p for p in raiz.glob("mesas_*") if p.is_dir() and any(p.glob("escrutinio_congreso_*.csv*"))]
    if not cand:
        raise SystemExit(f"No hay carpetas mesas_* con ficheros escrutinio_congreso_NN en {raiz}")
    return max(cand, key=lambda p: p.stat().st_mtime)


def leer_provincia(fichero: Path) -> dict[str, dict]:
    """Suma las mesas de un fichero provincial por sección."""
    datos = gzip.decompress(fichero.read_bytes()) if fichero.suffix == ".gz" else fichero.read_bytes()
    sec: dict[str, dict] = {}
    for r in E.leer_mesas(E.texto(datos)):
        if r["mun"] == "999" or not r["seccion"].strip("0 "):            # voto exterior o totales, si los hubiera
            continue
        s = sec.setdefault(r["seccion_id"], {"censo": 0, "censo_escrutado": 0, "votantes": 0, "blancos": 0, "nulos": 0,
                                             "mesas": 0, "votos": {}, "siglas": {}})
        for k in ("censo", "censo_escrutado", "votantes", "blancos", "nulos"):
            s[k] += r[k]
        s["mesas"] += 1
        for p in r["partidos"]:
            if p["v"]:
                s["votos"][p["c"]] = s["votos"].get(p["c"], 0) + p["v"]
                s["siglas"].setdefault(p["c"], p["s"].strip())
    return sec


def _antes(prov: str) -> dict[str, tuple[int, list]]:
    """Por sección: censo de 2023 y % de PP, PSOE y Vox entonces (None si no estaba entre las tres primeras)."""
    f, fp = WEB / "sec" / f"{prov}.json", WEB / "partidos_sec.json"
    if not f.exists() or not fp.exists():
        return {}
    fam = {c: v[1] for c, v in json.loads(fp.read_text(encoding="utf-8")).get("2023", {}).items()}
    out = {}
    for s, h in json.loads(f.read_text(encoding="utf-8")).items():
        h = h.get("2023")
        if not h or h[4] + h[2] <= 0:
            continue
        val = h[4] + h[2]
        pct = []
        for fams in ANTES:
            v = sum(n for cod, n in h[5] if fam.get(cod) in fams)
            pct.append(round(100 * v / val, 1) if v else None)
        out[s] = (h[0], pct)
    return out


def provincia(sec: dict[str, dict], antes: dict) -> dict:
    tabla: list[list[str]] = []
    indice: dict[tuple[str, str], int] = {}
    out = {}
    for sid, s in sorted(sec.items()):
        cand = sum(s["votos"].values())
        validos = cand + s["blancos"]
        top = [(c, v) for c, v in sorted(s["votos"].items(), key=lambda x: -x[1]) if v >= UMBRAL * validos][:MAX]
        filas = []
        for cod, v in top:
            fam = E.espacio_api(cod, s["siglas"][cod])
            clave = (NOMBRE.get(fam, s["siglas"][cod]), fam)
            if clave not in indice:
                indice[clave] = len(tabla)
                tabla.append(list(clave))
            filas.append([indice[clave], v])
        a = antes.get(sid)
        comparable = a and a[0] and abs(s["censo"] - a[0]) <= 0.25 * a[0]
        entero = s["censo_escrutado"] >= s["censo"]
        fila = [s["censo"] if entero else s["censo_escrutado"], s["votantes"], validos, filas,
                a[1] if comparable else [None, None, None], s["mesas"]]
        if not entero:
            fila.append(round(100 * s["censo_escrutado"] / s["censo"], 2) if s["censo"] else 0)
        out[sid] = fila
    return {"p": tabla, "s": out}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("carpeta", nargs="?", type=Path)
    ap.add_argument("--salida", type=Path, default=SALIDA)
    a = ap.parse_args()
    carpeta = a.carpeta or ultima_carpeta()
    ficheros = sorted(carpeta.glob("escrutinio_congreso_*.csv*"))
    if not ficheros:
        raise SystemExit(f"No hay ficheros escrutinio_congreso_NN en {carpeta}")
    a.salida.mkdir(parents=True, exist_ok=True)
    tot = {"secciones": 0, "mesas": 0, "censo": 0, "votantes": 0, "blancos": 0, "nulos": 0, "candidaturas": 0}
    peso = 0
    for f in ficheros:
        prov = f.name.split("_")[-1][:2]
        try:
            sec = leer_provincia(f)
        except Exception as e:
            linea = (gzip.decompress(f.read_bytes()) if f.suffix == ".gz" else f.read_bytes()).split(b"\n", 1)[0]
            raise SystemExit(f"{f.name}: no se puede leer ({e}).\n  Primera línea: {len(linea)} bytes, {linea.count(b';')} "
                             f"separadores «;».\n  Empieza por: {linea[:160]!r}\n  Pega esto en la conversación con Claude.")
        for s in sec.values():
            tot["secciones"] += 1
            tot["mesas"] += s["mesas"]
            tot["candidaturas"] += sum(s["votos"].values())
            for k in ("censo", "votantes", "blancos", "nulos"):
                tot[k] += s[k]
        dato = provincia(sec, _antes(prov))
        destino = a.salida / f"{prov}.json"
        destino.write_text(json.dumps(dato, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        peso += destino.stat().st_size
    print(f"{carpeta.name}: {len(ficheros)} provincias, {tot['secciones']} secciones, {tot['mesas']} mesas; {peso // 1024} KB en {a.salida}")
    print("  suma de las mesas: " + ", ".join(f"{k} {v:,}".replace(",", ".") for k, v in tot.items() if k not in ("secciones", "mesas")))
    try:
        n = json.loads((WEB / "vivo_29n.json").read_text(encoding="utf-8"))["nacional"]
        ref = {"censo": n["censo"], "votantes": n["votantes"], "blancos": n["blancos"], "nulos": n["nulos"], "candidaturas": n["candidaturas"]}
        print("  recuento nacional:  " + ", ".join(f"{k} {v:,}".replace(",", ".") for k, v in ref.items()))
        dif = {k: tot[k] - v for k, v in ref.items() if abs(tot[k] - v) > 0.002 * max(v, 1)}
        print("  CUADRA con el recuento nacional (diferencias menores del 0,2 %)." if not dif
              else f"  OJO, NO CUADRA: {dif}. No publicar sin revisarlo.")
    except Exception as e:
        print(f"  (no se pudo comparar con el recuento nacional: {e})")
    print("  Falta subirlo: git add web/embed/datos/sec; git commit; git push")


if __name__ == "__main__":
    main()
