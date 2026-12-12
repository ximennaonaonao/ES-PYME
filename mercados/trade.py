"""Importaciones anuales desde el mundo (USD corrientes), UN Comtrade Preview."""

import json
import logging
import math
import re
import time
from datetime import datetime, timezone
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen


ENDPOINT = "https://comtradeapi.un.org/public/v1/preview/C/A/HS"
LIMIT = 500


def source_url(code, year):
    """Una consulta por código, con todos los declarantes y sin desgloses."""
    if not isinstance(code, str) or not re.fullmatch(r"(?:[0-9]{2}){1,3}", code):
        raise ValueError(f"Código HS inválido: {code!r}. Use 2, 4 o 6 cifras.")
    return ENDPOINT + "?" + urlencode({
        "period": year, "cmdCode": code, "flowCode": "M", "partnerCode": 0,
        "partner2Code": 0, "customsCode": "C00", "motCode": 0,
        "maxRecords": LIMIT, "includeDesc": "true",
    })


def _download(url):
    for attempt in range(4):
        pause = 4 * (2 ** attempt)
        try:
            with urlopen(url, timeout=40) as response:
                return json.load(response)
        except HTTPError as exc:
            if attempt == 3 or (exc.code != 429 and exc.code < 500):
                raise
            wait = exc.headers.get("Retry-After", "")
            if wait.isdigit():
                if int(wait) > 120:
                    raise
                pause = max(pause, int(wait))
        except (OSError, HTTPException):
            if attempt == 3:
                raise
        time.sleep(pause)


def _by_iso(payload, code, year):
    """Rechaza respuestas truncadas, mezcladas o con dos valores por país."""
    rows = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(rows, list) or payload.get("count") != len(rows) or len(rows) >= LIMIT:
        raise ValueError("Respuesta de UN Comtrade inválida o posiblemente truncada.")
    expected = {
        "typeCode": "C", "freqCode": "A", "refYear": year, "cmdCode": code,
        "flowCode": "M", "partnerCode": 0, "partner2Code": 0,
        "customsCode": "C00", "motCode": 0,
    }
    data = {}
    for row in rows:
        if not isinstance(row, dict) or any(row.get(k) != v for k, v in expected.items()):
            raise ValueError("El desglose devuelto no coincide con la consulta.")
        # Los códigos numéricos de Comtrade y M49 difieren, p. ej. en Francia e India.
        iso = row.get("reporterISO")
        if not isinstance(iso, str) or not iso or iso in data or "primaryValue" not in row:
            raise ValueError(f"Registro incompleto o duplicado para {iso!r}.")
        value = row["primaryValue"]
        if value is not None and (type(value) not in (int, float)
                                  or not math.isfinite(value) or value < 0):
            raise ValueError(f"Importe inválido para {iso}.")
        data[iso] = row
    return data


def fetch(markets, codes, year):
    """Devuelve todas las combinaciones país × HS, incluidas las ausencias."""
    result = []
    for index, code in enumerate(codes):
        url = source_url(code, year)
        if index:
            time.sleep(4)  # La vista previa pública limita la frecuencia de consultas.
        try:
            data = _by_iso(_download(url), code, year)
            retrieved = datetime.now(timezone.utc).date().isoformat()
        except (OSError, HTTPException, ValueError) as exc:
            logging.warning("No se pudo consultar UN Comtrade HS %s, %s (%s)", code, year, exc)
            data, retrieved = {}, None
        for market in markets:
            iso = market["iso3"]
            row = data.get(iso, {})
            value = row.get("primaryValue")
            status = "ok" if value is not None else ("missing" if retrieved else "error")
            result.append({
                "iso3": iso, "key": "hs_" + code, "value": value,
                "year": year if value is not None else None, "url": url,
                "retrieved": retrieved, "status": status,
                "classification": row.get("classificationCode"),
                "reporter_code": row.get("reporterCode"),
            })
    return result
