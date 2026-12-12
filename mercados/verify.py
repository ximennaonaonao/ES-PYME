"""Comprobación sin red de la edición que va a publicar GitHub Actions."""
from pathlib import Path
from tempfile import TemporaryDirectory

from . import model, pipeline


def check_coverage(report):
    """Permitir ausencias individuales, pero impedir publicar una consulta fallida."""
    present = set()
    for iso, market in report["markets"].items():
        for key, obs in market["obs"].items():
            if obs["status"] == "error":
                raise ValueError(f"Consulta fallida en {iso}/{key}")
            if obs["value"] is not None:
                present.add(key)
    for name, profile in report["profiles"].items():
        empty = sorted(set(profile["weights"]) - present)
        if empty:
            raise ValueError(f"Series activas vacías en {name}: {', '.join(empty)}")
        if not any(r["rank"] is not None for r in profile["rows"].values()):
            raise ValueError(f"Sin destinos clasificados en {name}")


def check_exports(report, docs):
    """Exigir que los CSV, datos del panel y SVG correspondan a la misma edición."""
    for name in ("index.html", "styles.css", "app.js", "atlas.svg"):
        if not (docs / name).is_file() or not (docs / name).stat().st_size:
            raise ValueError(f"Archivo del panel ausente o vacío: {name}")
    with TemporaryDirectory() as temp:
        expected = Path(temp)
        pipeline.write_report(report, expected)
        for path in expected.rglob("*"):
            if path.is_file():
                relative = path.relative_to(expected)
                actual = docs / relative
                if not actual.is_file() or path.read_bytes() != actual.read_bytes():
                    raise ValueError(f"Salida ausente o distinta de la instantánea: {relative}")


def main():
    root = pipeline.ROOT
    cfg = model.load_config(root / "config/model.yaml")
    markets = pipeline.read_markets(root / "config/markets.csv")
    data = pipeline.sources(cfg, markets, refresh=False)
    report = pipeline.assemble(cfg, markets, data)
    check_coverage(report)
    check_exports(report, root / "docs")
    print(f"Edición verificada sin red · {len(markets)} mercados · "
          f"{len(report['profiles'])} perfiles")


if __name__ == "__main__":
    main()
