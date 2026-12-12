"""OCDE, cuentas de salud. Aparatos terapéuticos y otros bienes médicos duraderos."""

import csv
import io
import logging
import math
import time
from datetime import datetime, timezone
from http.client import HTTPException
from urllib.request import Request, urlopen


# Orden de la clave SDMX de DSD_SHA 1.1 tras REF_AREA (todos los países).
DIMENSIONS = {
    "FREQ": "A",
    "MEASURE": "EXP_HEALTH",
    "UNIT_MEASURE": "USD_PPP_PS",
    "FINANCING_SCHEME": "_T",
    "FINANCING_SCHEME_REV": "_Z",
    "FUNCTION": "HC52",
    "MODE_PROVISION": "_T",
    "PROVIDER": "_T",
    "FACTOR_PROVISION": "_Z",
    "ASSET_TYPE": "_Z",
    "PRICE_BASE": "V",
}


def _download(url):
    request = Request(url, headers={"User-Agent": "Mercados-Pyme/1.0", "Accept": "text/csv"})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=45) as response:
                return response.read().decode("utf-8-sig")
        except (OSError, HTTPException):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def _latest(payload, start, end):
    rows = csv.DictReader(io.StringIO(payload), strict=True)
    needed = {"REF_AREA", "TIME_PERIOD", "OBS_VALUE", "UNIT_MULT", *DIMENSIONS}
    if not needed.issubset(rows.fieldnames or []):
        raise ValueError("Formato SDMX-CSV inesperado")
    latest = {}
    for row in rows:
        iso, year = row["REF_AREA"], int(row["TIME_PERIOD"])
        if not start <= year <= end or any(row[k] != v for k, v in DIMENSIONS.items()):
            raise ValueError("Serie o período fuera de la consulta OCDE")
        flags = [row.get(k) for k in ("OBS_STATUS", "OBS_STATUS2", "OBS_STATUS3")]
        # O/M/L/H/Q: sin valor. F: previsión. K: total incluido en otra categoría.
        if row["OBS_VALUE"] == "" or {"O", "M", "L", "H", "Q", "F", "K"}.intersection(flags):
            continue
        value = float(row["OBS_VALUE"])
        if row["UNIT_MULT"] != "0" or not math.isfinite(value) or value < 0:
            raise ValueError("Gasto o multiplicador inesperado en la OCDE")
        if iso not in latest or year > latest[iso][0]:
            latest[iso] = year, value, ",".join(filter(None, flags))
    return latest


def source_url(start, end):
    key = ".".join(DIMENSIONS.values())
    return (
        f"https://sdmx.oecd.org/public/rest/data/OECD.ELS.HD,DSD_SHA@DF_SHA,1.1/.{key}"
        f"?startPeriod={start}&endPeriod={end}&format=csvfile"
    )


def fetch(markets, start, end):
    """Gasto anual por habitante en USD PPA a precios corrientes, sin interpolar."""
    if start > end:
        raise ValueError("El año inicial debe ser anterior o igual al final")
    url = source_url(start, end)
    try:
        latest = _latest(_download(url), start, end)
        retrieved = datetime.now(timezone.utc).date().isoformat()
    except (OSError, HTTPException, csv.Error, KeyError, TypeError, ValueError) as exc:
        logging.warning("No se pudo consultar la OCDE (%s)", exc)
        latest, retrieved = {}, None
    result = []
    for market in markets:
        iso = market["iso3"]
        year, value, flags = latest.get(iso, (None, None, None))
        status = "ok" if value is not None else "missing"
        result.append({
            "iso3": iso,
            "key": "oecd",
            "value": value,
            "year": year,
            "url": url,
            "retrieved": retrieved,
            "status": status if retrieved else "error",
            "flags": flags or None,
        })
    return result
