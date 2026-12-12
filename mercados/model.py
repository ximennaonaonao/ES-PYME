"""Perfiles, percentiles, puntuaciones y escenarios de sensibilidad."""
import math
import re
from bisect import bisect_left, bisect_right

import yaml

from . import wdi


class UniqueLoader(yaml.SafeLoader):
    """Evitar que una clave YAML repetida oculte un código o un peso."""

    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep)
        if len(result) != len(node.value):
            raise ValueError(f"Clave YAML duplicada cerca de la línea {node.start_mark.line + 1}")
        return result


def normalized(weights):
    """Descartar los indicadores inactivos y dividir por la suma de pesos."""
    if any(type(w) not in (int, float) or not math.isfinite(w) or w < 0 for w in weights.values()):
        raise ValueError("Los pesos deben ser números finitos no negativos")
    total = math.fsum(weights.values())
    if total == 0:
        raise ValueError("Se necesita al menos un peso positivo")
    return {k: v / total for k, v in weights.items() if v}


def load_config(path):
    with path.open(encoding="utf-8") as f:
        cfg = yaml.load(f, Loader=UniqueLoader)
    if not all(type(cfg[k]) is int for k in ("start", "end", "trade_year")) or not (
            1960 <= cfg["start"] <= cfg["trade_year"] <= cfg["end"]):
        raise ValueError("Compruebe el intervalo de años y el año de comercio")
    hs = {}
    if "general" not in cfg["profiles"]:
        raise ValueError("Falta el perfil general")
    for raw, item in cfg["hs"].items():
        if not isinstance(raw, str) or not re.fullmatch(r"[0-9]{2}(?:\.?[0-9]{2}){0,2}", raw):
            raise ValueError(f"Código HS no válido: {raw!r}. Use comillas y 2, 4 o 6 cifras")
        code = raw.replace(".", "")
        if any(code.startswith(other) or other.startswith(code) for other in hs):
            raise ValueError(f"Partidas HS solapadas o duplicadas: {code}")
        if item["sector"] == "general" or item["sector"] not in cfg["profiles"]:
            raise ValueError(f"Sector sin perfil para HS {code}")
        normalized({"share": item["share"]})
        hs[code] = item
    cfg["hs"] = hs
    for name, profile in cfg["profiles"].items():
        if not re.fullmatch("[a-z][a-z0-9_]*", name):
            raise ValueError(f"Identificador de perfil no válido: {name}")
        weights = profile["weights"].copy()
        if set(weights) != set(wdi.INDICATORS) | {"imports"}:
            raise ValueError(f"Revise las claves de los pesos de {name}")
        normalized(weights)
        shares = normalized({"hs_" + k: v["share"] for k, v in hs.items()
                             if name == "general" or v["sector"] == name})
        imports = weights.pop("imports")
        weights.update({k: imports * s for k, s in shares.items()})
        profile["codes"] = list(shares)
        profile["weights"] = normalized(weights)
    return cfg


def percentiles(values):
    """Percentil empírico con rango medio para empates. No imputar ausencias."""
    data = sorted(v for v in values.values() if v is not None)
    if len(data) < 2:
        return {iso: None for iso in values}
    return {
        iso: (50.0 * (bisect_left(data, x) + bisect_right(data, x) - 1) / (len(data) - 1)
              if x is not None else None)
        for iso, x in values.items()
    }


def classify(columns, weights):
    """Exigir todas las variables activas. España se puntúa pero no compite."""
    scores = {}
    for iso, row in columns.items():
        scores[iso] = (round(math.fsum(row[k] * w for k, w in weights.items()), 8)
                       if all(row[k] is not None for k in weights) else None)
    ordered = sorted((s for iso, s in scores.items() if iso != "ESP" and s is not None),
                     reverse=True)
    ranks = {}
    for i, score in enumerate(ordered, 1):
        ranks.setdefault(score, i)
    return {iso: {"score": s, "rank": ranks.get(s) if iso != "ESP" else None}
            for iso, s in scores.items()}


def evaluate(columns, weights):
    """El universo y los percentiles se mantienen fijos en los escenarios."""
    base = classify(columns, weights)
    scenarios = []
    groups = {k: [k] for k in weights}
    codes = [k for k in weights if k.startswith("hs_")]
    if len(codes) > 1:
        groups["imports"] = codes  # Cambio del bloque YAML, manteniendo su composición.
    for key, keys in groups.items():
        for change in (-20, 20):
            changed = normalized({k: w * (1 + change / 100) if k in keys else w
                                  for k, w in weights.items()})
            result = classify(columns, changed)
            scenarios.append({"key": key, "change": change,
                              "baseWeight": math.fsum(weights[k] for k in keys),
                              "weight": math.fsum(changed[k] for k in keys), "rows": result})
    for iso, entry in base.items():
        positions = [entry["rank"]] + [s["rows"][iso]["rank"] for s in scenarios]
        if entry["rank"] is None:
            entry.update(best=None, worst=None)
        else:
            entry.update(best=min(positions), worst=max(positions))
    return base, scenarios
