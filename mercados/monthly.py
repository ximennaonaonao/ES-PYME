"""Elegir un año común con cobertura suficiente y actualizar la edición mensual."""
from datetime import datetime, timezone
import json
import re
import time

from . import model, pipeline, trade


def coverage(rows, codes, countries):
    """Contar los mercados con todas las partidas de la cesta."""
    needed = {"hs_" + code for code in codes}
    seen = {iso: set() for iso in countries}
    for r in rows:
        if r["iso3"] in seen and r["status"] == "ok":
            seen[r["iso3"]].add(r["key"])
    return sum(needed <= keys for keys in seen.values())


def set_years(text, end, trade_year):
    for key, year in (("end", end), ("trade_year", trade_year)):
        text, changes = re.subn(rf"^{key}:[ \t]*\d+", f"{key}: {year}", text, flags=re.MULTILINE)
        if changes != 1:
            raise ValueError(f"No se puede identificar {key} en model.yaml")
    return text


def run():
    config = pipeline.ROOT / "config/model.yaml"
    original = config.read_text(encoding="utf-8")
    cfg = model.load_config(config)
    markets = pipeline.read_markets(pipeline.ROOT / "config/markets.csv")
    countries = {m["iso3"] for m in markets}
    codes = list(cfg["hs"])
    year = cfg["trade_year"]
    end = max(cfg["end"], datetime.now(timezone.utc).year - 1)
    baseline = json.loads((pipeline.ROOT / "data/trade.json").read_text(encoding="utf-8"))
    minimum = max(1, coverage(baseline, codes, countries))
    # Avanzar al año cerrado más reciente que conserve al menos la cobertura anterior.
    for candidate in range(end, year, -1):
        rows = trade.fetch(markets, codes, candidate)
        time.sleep(4)
        if any(r["status"] == "error" for r in rows):
            raise ValueError(f"Error al consultar el comercio de {candidate}")
        count = coverage(rows, codes, countries)
        print(f"Comercio {candidate}: {count} mercados completos, mínimo {minimum}")
        if count >= minimum:
            year = candidate
            break
    print(f"Edición mensual hasta {end}, comercio de {year}")
    config.write_text(set_years(original, end, year), encoding="utf-8")
    try:
        pipeline.run(refresh=True)
    except BaseException:
        config.write_text(original, encoding="utf-8")
        raise


if __name__ == "__main__":
    run()
