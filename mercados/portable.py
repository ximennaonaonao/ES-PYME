"""Empaquetar la última edición del sitio en un solo fichero HTML sin servidor."""
import argparse
import base64
import json
import re
from pathlib import Path


def data_uri(file, mime):
    return "data:" + mime + ";base64," + base64.b64encode(file.read_bytes()).decode("ascii")


def script(code):
    # Un texto de la configuración podría incluir un cierre de etiqueta.
    safe = re.sub(r"</script", lambda m: "<\\/" + m[0][2:], code, flags=re.IGNORECASE)
    return "<script>\n" + safe + "\n</script>"


def build(docs):
    def read(name):
        return (docs / name).read_text(encoding="utf-8")

    html = read("index.html")
    html = html.replace('"atlas.svg"', '"' + data_uri(docs / "atlas.svg", "image/svg+xml") + '"')
    html = html.replace('<link rel="stylesheet" href="styles.css">',
                        "<style>\n" + read("styles.css") + "</style>")
    files = ("markets.csv", "sensitivity.csv")
    assets = {name: data_uri(docs / name, "text/csv") for name in files}
    html = html.replace('href="markets.csv" download', 'href="' + assets["markets.csv"] +
                        '" download="markets.csv"')
    # La URL de markets.csv ya está en la cabecera. Reutilizarla en el script.
    del assets["markets.csv"]
    scripts = script("window.ATLAS_ASSETS = " + json.dumps(assets) + ";\n" +
                     'window.ATLAS_ASSETS["markets.csv"] = document.getElementById("download").href;')
    for name in ("data.js", "app.js"):
        html = html.replace(f'<script defer src="{name}"></script>', "")
        scripts += script(read(name))
    return html.replace("</body>", scripts + "\n</body>")


def main():
    parser = argparse.ArgumentParser(description="Exportar el panel y sus descargas en un HTML.")
    parser.add_argument("destino", type=Path, help="Fichero .html fuera de docs/")
    path = parser.parse_args().destino.resolve()
    docs = Path(__file__).resolve().parents[1] / "docs"
    if path.suffix.lower() != ".html" or docs in path.parents:
        parser.error("Use un fichero .html fuera de docs/")
    path.write_text(build(docs), encoding="utf-8")


if __name__ == "__main__":
    main()
