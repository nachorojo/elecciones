"""Copia de la web que funciona abriéndola desde disco (file://), para capturarla en vídeo.

    python herramientas/empaquetar_video.py CARPETA_DESTINO [--provincias 28,08]

Qué hace con una copia de web/ (la web publicada no se toca):
  - cada .json / .geojson / .csv pasa a ser «<fichero>.js» (lo carga herramientas/video/video.js, que sustituye fetch);
  - quita la puerta (puerta.js) de las páginas internas;
  - Leaflet se copia a lib/ (se descarga de cdnjs al empaquetar);
  - las direcciones que se enseñan en pantalla (galería de OBS, módulos, redes) muestran la de la web
    publicada, no la ruta del disco;
  - de los datos por sección solo se llevan las provincias pedidas (por defecto Madrid): pesan 96 MB todas.
Quedan por la red: las calles del IGN y el buscador de direcciones de CartoCiudad en embed/mapa.html.
"""
import argparse, json, re, shutil, sys, urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
WEB, PLANTILLAS = RAIZ / "web", Path(__file__).resolve().parent / "video"
CDN = "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/"
PUBLICA = "https://elecciones2030.netlify.app/"
DATOS = {".json", ".geojson", ".csv"}


def sustituir(fichero: Path, cambios):
    t = fichero.read_text(encoding="utf-8")
    for viejo, nuevo in cambios:
        if viejo not in t:
            sys.exit(f"{fichero.name}: no encuentro «{viejo[:60]}»; la página ha cambiado, revisar el empaquetador")
        t = t.replace(viejo, nuevo)
    fichero.write_text(t, encoding="utf-8")


def empaquetar(destino: Path, provincias):
    if destino.exists():
        shutil.rmtree(destino)

    def fuera(carpeta, nombres):
        if "sec" not in Path(carpeta).relative_to(WEB).parts:
            return []
        return [n for n in nombres if Path(n).suffix in DATOS and Path(n).stem not in provincias]
    shutil.copytree(WEB, destino, ignore=fuera)
    (destino / "puerta.js").unlink()

    # Datos → .js
    n = 0
    for f in sorted(destino.rglob("*")):
        if f.suffix not in DATOS or not f.is_file():
            continue
        texto = f.read_text(encoding="utf-8")
        valor = json.dumps(texto) if f.suffix == ".csv" else json.dumps(json.loads(texto), ensure_ascii=False, separators=(",", ":"))
        valor = valor.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
        ruta = f.relative_to(destino).as_posix()
        f.with_name(f.name + ".js").write_text(f"__dato({json.dumps(ruta)},{valor});\n", encoding="utf-8")
        f.unlink(); n += 1

    # Leaflet en local
    lib = destino / "lib"; lib.mkdir()
    for nombre in ("leaflet.min.js", "leaflet.min.css"):
        with urllib.request.urlopen(CDN + nombre, timeout=60) as r:
            (lib / nombre).write_bytes(r.read())
    shutil.copy(PLANTILLAS / "video.js", destino / "video.js")
    for js in ("municipios.js", "secciones.js"):
        sustituir(destino / js, [(CDN + "leaflet", "lib/leaflet")])
    sustituir(destino / "embed" / "mapa.html", [(CDN + "leaflet.min.css", "../lib/leaflet.min.css"), (CDN + "leaflet.min.js", "../lib/leaflet.min.js")])

    # Páginas: fuera la puerta, dentro video.js (lo primero que se ejecuta)
    for h in destino.rglob("*.html"):
        base = "../" * (len(h.relative_to(destino).parts) - 1)
        t = h.read_text(encoding="utf-8")
        t = re.sub(r'<script src="(\.\./)?puerta\.js"></script>\n?', "", t)
        t, k = re.subn(r"(<meta charset=[^>]*>)", rf'\1\n<script src="{base}video.js"></script>', t, count=1)
        if not k:
            sys.exit(f"{h}: sin <meta charset>")
        h.write_text(t, encoding="utf-8")

    # Direcciones que se ven en pantalla
    # (desde disco, «directo/?vista=…» abriría el listado de la carpeta: los marcos apuntan a index.html)
    sustituir(destino / "directo" / "galeria.html", [
        ('.replace(/index\\.html$/, "")', ""),
        ("{ value: real, readOnly: true }", f'{{ value: real.replace(base, "{PUBLICA}directo/"), readOnly: true }}')])
    sustituir(destino / "directo" / "redes.html", [("location.origin + location.pathname", f'"{PUBLICA}directo/redes.html"')])
    real, prueba = '<option value="real">el recuento real</option>', '<option value="prueba">datos de prueba</option>'
    sustituir(destino / "embeds.html", [(prueba + real, real + prueba)])      # la vista previa abre con el recuento real
    sustituir(destino / "embeds.html", [("t.value = c;", f't.value = c.split(BASE).join("{PUBLICA}embed/");')])

    shutil.copy(PLANTILLAS / "ficha.md", destino / "ficha.md")
    peso = sum(f.stat().st_size for f in destino.rglob("*") if f.is_file()) / 1e6
    print(f"{destino}: {n} ficheros de datos convertidos, {peso:.1f} MB. Secciones: provincias {', '.join(sorted(provincias))}.")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("destino", type=Path)
    a.add_argument("--provincias", default="28", help="provincias con datos por sección, separadas por comas (por defecto 28)")
    x = a.parse_args()
    empaquetar(x.destino.resolve(), set(x.provincias.split(",")))
