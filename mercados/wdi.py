"""World Development Indicators del Banco Mundial. Una consulta por serie."""

import json
import logging
import math
import time
from datetime import datetime, timezone
from http.client import HTTPException
from urllib.request import Request, urlopen


INDICATORS = {
    "gdp": "NY.GDP.PCAP.CD",
    "age65": "SP.POP.65UP.TO.ZS",
    "health": "SH.XPD.CHEX.GD.ZS",
    "customs": "LP.LPI.CUST.XQ",
    "logistics": "LP.LPI.OVRL.XQ",
}


def _download(url):
    request = Request(url, headers={"Accept": "application/json"})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=40) as response:
                return json.load(response)
        except (OSError, HTTPException, json.JSONDecodeError):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def _latest(payload, indicator, start, end):
    """Conservar el año real del último dato de cada país, incluidos los ceros."""
    meta, observations = payload
    if str(meta["sourceid"]) != "2" or int(meta["pages"]) != 1:
        raise ValueError("La fuente no es WDI o la consulta abarca varias páginas")
    if int(meta["total"]) != len(observations):
        raise ValueError("Respuesta WDI incompleta")
    latest = {}
    for row in observations:
        year, iso, value = int(row["date"]), row["countryiso3code"], row["value"]
        if row["indicator"]["id"] != indicator or not start <= year <= end:
            raise ValueError("Indicador o año fuera de la consulta WDI")
        if value is None:
            continue
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError("Dato WDI no numérico o no finito")
        if iso not in latest or year > latest[iso][0]:
            latest[iso] = year, value
    return latest


def source_url(indicator, start, end):
    # Actualmente WDI devuelve 266 economías y agregados por año.
    per_page = max(2000, 300 * (end - start + 1))
    return (
        f"https://api.worldbank.org/v2/country/all/indicator/{indicator}"
        f"?date={start}:{end}&format=json&per_page={per_page}"
    )


def fetch(markets, start, end):
    """Descargar las series WDI y distinguir ausencia de datos de fallo de red."""
    if start > end:
        raise ValueError("El año inicial debe ser anterior o igual al final")
    codes = [market["iso3"] for market in markets]
    result = []
    for key, indicator in INDICATORS.items():
        url = source_url(indicator, start, end)
        try:
            latest = _latest(_download(url), indicator, start, end)
            retrieved = datetime.now(timezone.utc).date().isoformat()
        except (OSError, HTTPException, ValueError, TypeError, KeyError) as exc:
            logging.warning("No se pudo consultar WDI %s (%s)", indicator, exc)
            latest, retrieved = {}, None
        for iso in codes:
            year, value = latest.get(iso, (None, None))
            status = "ok" if value is not None else "missing"
            result.append({
                "iso3": iso,
                "key": key,
                "value": value,
                "year": year,
                "url": url,
                "retrieved": retrieved,
                "status": status if retrieved else "error",
            })
    return result
