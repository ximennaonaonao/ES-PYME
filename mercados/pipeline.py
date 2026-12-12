"""Datos trazables y salidas estáticas. No hay peticiones desde el navegador."""
import csv
import json
import math
import re
from collections import Counter
from datetime import date
from itertools import chain
from pathlib import Path
from tempfile import TemporaryDirectory

from . import model, oecd, trade, wdi

ROOT = Path(__file__).resolve().parents[1]
NA = "no consta"


def read_markets(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        markets = list(csv.DictReader(f))
    if not markets or len({m["iso3"] for m in markets}) != len(markets):
        raise ValueError("Lista de mercados vacía o con países repetidos")
    for m in markets:
        if not re.fullmatch("[A-Z]{3}", m["iso3"]) or not re.fullmatch("[A-Z]{2}", m["iso2"]):
            raise ValueError(f"Código de país incorrecto: {m}")
    return markets


def indicators(cfg):
    info = {
        "gdp": ("PIB por habitante", "USD"),
        "age65": ("Población de 65 años o más", "%"),
        "health": ("Gasto sanitario corriente", "% del PIB"),
        "customs": ("Eficiencia aduanera", "1–5"),
        "logistics": ("Desempeño logístico", "1–5"),
    }
    meta = {key: {"label": label, "unit": unit, "source": "Banco Mundial",
                  "series": wdi.INDICATORS[key],
                  "url": wdi.source_url(wdi.INDICATORS[key], cfg["start"], cfg["end"])}
            for key, (label, unit) in info.items()}
    for code, item in cfg["hs"].items():
        meta["hs_" + code] = {
            "label": item["label"], "unit": "USD", "series": "HS " + code,
            "source": "UN Comtrade", "url": trade.source_url(code, cfg["trade_year"]),
        }
    meta["oecd"] = {"label": "Aparatos terapéuticos y otros bienes médicos duraderos",
                    "unit": "USD PPA/hab.", "source": "OCDE", "series": "SHA HC52",
                    "url": oecd.source_url(cfg["start"], cfg["end"])}
    return meta


def sources(cfg, markets, refresh):
    if not refresh:
        return {k: json.loads((ROOT / "data" / (k + ".json")).read_text(encoding="utf-8"))
                for k in ("wdi", "trade", "oecd")}
    years = cfg["start"], cfg["end"]
    return {
        "wdi": wdi.fetch(markets, *years),
        "trade": trade.fetch(markets, list(cfg["hs"]), cfg["trade_year"]),
        "oecd": oecd.fetch(markets, *years),
    }


def assemble(cfg, markets, data):
    meta = indicators(cfg)
    by_iso = {m["iso3"]: dict(m, obs={}, pct={}) for m in markets}
    for rows in data.values():
        for obs in rows:
            iso, key, value = obs["iso3"], obs["key"], obs["value"]
            if iso not in by_iso or key not in meta:
                continue  # Permite excluir mercados o códigos sin volver a consultar.
            if key in by_iso[iso]["obs"] or obs["url"] != meta[key]["url"]:
                raise ValueError(f"{iso}/{key}: duplicado o consulta distinta. Use --refresh")
            status = obs["status"]
            if status not in {"ok", "missing", "error"} or (value is not None) != (status == "ok"):
                raise ValueError(f"{iso}/{key}: el estado no coincide con el valor")
            if status != "error":
                date.fromisoformat(obs["retrieved"])
            year = obs["year"]
            if value is not None:
                if type(value) not in (int, float) or not math.isfinite(value):
                    raise ValueError(f"{iso}/{key}: valor no numérico o no finito")
                if not cfg["start"] <= year <= cfg["end"] or (
                        key.startswith("hs_") and year != cfg["trade_year"]):
                    raise ValueError(f"{iso}/{key}: año incoherente")
            elif year is not None:
                raise ValueError(f"{iso}/{key}: ausencia con año de observación")
            by_iso[iso]["obs"][key] = {k: v for k, v in obs.items()
                                       if k not in ("iso3", "key", "url")}
    for iso, m in by_iso.items():
        missing = meta.keys() - m["obs"].keys()
        if missing:
            raise ValueError(f"{iso}: faltan consultas de {sorted(missing)}. Use --refresh")
    for key in meta:
        if key == "oecd":
            continue
        pc = model.percentiles({iso: m["obs"][key]["value"] for iso, m in by_iso.items()})
        for iso, p in pc.items():
            by_iso[iso]["pct"][key] = p

    profiles = {}
    columns = {iso: m["pct"] for iso, m in by_iso.items()}
    for name, profile in cfg["profiles"].items():
        base, scenarios = model.evaluate(columns, profile["weights"])
        for iso, row in base.items():
            values = [by_iso[iso]["obs"][k]["value"] for k in profile["codes"]]
            row["imports"] = round(math.fsum(values), 6) if None not in values else None
        profiles[name] = {**profile, "rows": base, "scenarios": scenarios}
    dates = sorted({o["retrieved"] for m in by_iso.values() for o in m["obs"].values()
                    if o["retrieved"]})
    return {"start": cfg["start"], "end": cfg["end"], "tradeYear": cfg["trade_year"],
            "dates": dates, "markets": by_iso, "meta": meta, "profiles": profiles}


def market_rows(report):
    """Una fila por país y una familia de columnas de procedencia por serie."""
    for iso, market in report["markets"].items():
        row = {k: market[k] for k in ("iso3", "market", "region")}
        for name, p in report["profiles"].items():
            for field in ("rank", "score", "best", "worst", "imports"):
                row[name + "_" + field] = p["rows"][iso][field]
        for key, meta in report["meta"].items():
            obs = market["obs"][key]
            row[key] = obs["value"]
            row[key + "_year"] = obs["year"]
            row[key + "_source_url"] = meta["url"]
            row[key + "_retrieved"] = obs["retrieved"]
            row[key + "_status"] = obs["status"]
            if key != "oecd":
                row[key + "_percentile"] = market["pct"][key]
            else:
                row["oecd_flags"] = obs.get("flags")
            if key.startswith("hs_"):
                row[key + "_classification"] = obs.get("classification")
                row[key + "_reporter_code"] = obs.get("reporter_code")
        yield row


def sensitivity_rows(report):
    for name, p in report["profiles"].items():
        for s in p["scenarios"]:
            for iso, res in s["rows"].items():
                base, rank = p["rows"][iso], res["rank"]
                yield {"profile": name, "iso3": iso, "market": report["markets"][iso]["market"],
                       "indicator": s["key"], "change_pct": s["change"],
                       "weight_base": s["baseWeight"], "weight_new": s["weight"],
                       "score_base": base["score"], "score_new": res["score"],
                       "rank_base": base["rank"], "rank_new": rank,
                       "places_gained": base["rank"] - rank if rank is not None else None}


def write_csv(path, rows):
    rows = iter(rows)
    first = next(rows)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(first), lineterminator="\n")
        writer.writeheader()
        for row in chain([first], rows):
            writer.writerow({k: NA if v is None else v for k, v in row.items()})


def write_report(report, directory):
    from . import charts
    from .portable import data_uri
    write_csv(directory / "markets.csv", market_rows(report))
    write_csv(directory / "sensitivity.csv", sensitivity_rows(report))
    # En file:// algunos navegadores abren los SVG en vez de descargarlos.
    chart_uris = {}
    for name, p in report["profiles"].items():
        folder = directory / "charts" / name
        folder.mkdir(parents=True, exist_ok=True)
        ranked = [{**report["markets"][iso], **r} for iso, r in p["rows"].items()
                  if r["rank"] is not None]
        charts.render(ranked, p["label"], folder)
        for path in sorted(folder.glob("*.svg")):
            chart_uris[path.relative_to(directory).as_posix()] = data_uri(path, "image/svg+xml")
    payload = json.dumps({**report, "charts": chart_uris}, ensure_ascii=False,
                         allow_nan=False, separators=(",", ":"))
    (directory / "data.js").write_text("window.ATLAS = " + payload + ";\n", encoding="utf-8")


def run(refresh=False, allow_partial=False):
    cfg = model.load_config(ROOT / "config/model.yaml")
    markets = read_markets(ROOT / "config/markets.csv")
    data = sources(cfg, markets, refresh)
    report = assemble(cfg, markets, data)
    counts = Counter(o["status"] for m in report["markets"].values() for o in m["obs"].values())
    print(f"{len(markets)} mercados · {counts['ok']} datos · {counts['missing']} ausencias "
          f"· {counts['error']} errores")
    if refresh and counts["error"] and not allow_partial:
        raise ValueError("Fallaron consultas. Se conservan los ficheros previos. "
                         "Reintente o use --refresh --allow-partial para publicar las ausencias.")
    # Generar y comprobar todo antes de reemplazar los ficheros públicos.
    with TemporaryDirectory(dir=ROOT) as temp:
        staging = Path(temp)
        docs = staging / "docs"
        docs.mkdir()
        write_report(report, docs)
        if refresh:
            (staging / "data").mkdir()
            for source, rows in data.items():
                target = staging / "data" / (source + ".json")
                target.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n",
                                  encoding="utf-8")
        for path in staging.rglob("*"):
            if path.is_file():
                dest = ROOT / path.relative_to(staging)
                dest.parent.mkdir(parents=True, exist_ok=True)
                path.replace(dest)
    for name, profile in report["profiles"].items():
        ranked = sum(r["rank"] is not None for r in profile["rows"].values())
        print(f"{name}: {ranked} destinos con puesto · {len(profile['scenarios'])} escenarios")
