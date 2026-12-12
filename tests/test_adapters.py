"""Muestras reducidas de las tres API. Los casos límite solo modifican copias en memoria."""

import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from mercados import oecd, trade, wdi


HEALTH = "SH.XPD.CHEX.GD.ZS"
WDI_ROWS = [
    {"indicator": {"id": HEALTH}, "countryiso3code": "ESP", "date": "2024", "value": None},
    {"indicator": {"id": HEALTH}, "countryiso3code": "ESP", "date": "2023", "value": 9.2206583},
    {"indicator": {"id": HEALTH}, "countryiso3code": "HKG", "date": "2024", "value": None},
]
WDI_META = {"pages": 1, "sourceid": "2", "total": len(WDI_ROWS)}

ROBOT = {
    "typeCode": "C", "freqCode": "A", "refYear": 2024, "cmdCode": "847950",
    "reporterISO": "FRA", "reporterCode": 251, "partnerCode": 0, "partner2Code": 0,
    "classificationCode": "H6", "flowCode": "M", "customsCode": "C00", "motCode": 0,
    "primaryValue": 156742489.876,
}

SHA = """REF_AREA,FREQ,MEASURE,UNIT_MEASURE,FINANCING_SCHEME,FINANCING_SCHEME_REV,FUNCTION,MODE_PROVISION,PROVIDER,FACTOR_PROVISION,ASSET_TYPE,PRICE_BASE,TIME_PERIOD,OBS_VALUE,OBS_STATUS,OBS_STATUS2,OBS_STATUS3,UNIT_MULT
ESP,A,EXP_HEALTH,USD_PPP_PS,_T,_Z,HC52,_T,_T,_Z,_Z,V,2024,311.288,,,,0
ESP,A,EXP_HEALTH,USD_PPP_PS,_T,_Z,HC52,_T,_T,_Z,_Z,V,2023,306.483,,,,0
CHL,A,EXP_HEALTH,USD_PPP_PS,_T,_Z,HC52,_T,_T,_Z,_Z,V,2022,25.689,B,D,,0
"""


class WorldBankTests(unittest.TestCase):
    def test_latest_available_or_missing(self):
        markets = [{"iso3": "ESP"}, {"iso3": "HKG"}]
        with patch.object(wdi, "INDICATORS", {"health": HEALTH}), \
                patch.object(wdi, "_download", return_value=[WDI_META, WDI_ROWS]):
            esp, hkg = wdi.fetch(markets, 2020, 2024)
        self.assertEqual((esp["status"], esp["year"], esp["value"]), ("ok", 2023, 9.2206583))
        self.assertEqual((hkg["status"], hkg["year"], hkg["value"]), ("missing", None, None))
        self.assertTrue(hkg["retrieved"])
        self.assertIn(HEALTH, hkg["url"])

    def test_zero_is_an_observation(self):
        rows = [dict(WDI_ROWS[0], value=0), *WDI_ROWS[1:]]
        result = wdi._latest([WDI_META, rows], HEALTH, 2020, 2024)
        self.assertEqual(result["ESP"], (2024, 0))

    def test_reject_incomplete_or_wrong_series(self):
        for change in ({"pages": 2}, {"total": 4}, {"sourceid": "1"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                wdi._latest([dict(WDI_META, **change), WDI_ROWS], HEALTH, 2020, 2024)
        with self.assertRaises(ValueError):
            wdi._latest([WDI_META, WDI_ROWS], "NY.GDP.PCAP.CD", 2020, 2024)


class ComtradeTests(unittest.TestCase):
    def test_imports_by_iso_and_world_partner(self):
        markets = [{"iso3": "FRA", "m49": "250"}, {"iso3": "HTI", "m49": "332"}]
        with patch.object(trade, "_download", return_value={"count": 1, "data": [ROBOT]}):
            fra, hti = trade.fetch(markets, ["847950"], 2024)
        self.assertEqual((fra["value"], fra["reporter_code"]), (156742489.876, 251))
        self.assertEqual((hti["status"], hti["value"]), ("missing", None))
        query = parse_qs(urlsplit(fra["url"]).query)
        self.assertEqual((query["partnerCode"], query["flowCode"]), (["0"], ["M"]))
        self.assertEqual(query["cmdCode"], ["847950"])

    def test_zero_and_null_are_different(self):
        for value, status in [(0, "ok"), (None, "missing")]:
            payload = {"count": 1, "data": [dict(ROBOT, primaryValue=value)]}
            with self.subTest(value=value), patch.object(trade, "_download", return_value=payload):
                row, = trade.fetch([{"iso3": "FRA"}], ["847950"], 2024)
                self.assertEqual((row["value"], row["status"]), (value, status))

    def test_reject_mixed_duplicate_or_truncated_results(self):
        for rows in ([dict(ROBOT, flowCode="X")], [dict(ROBOT, partnerCode=724)],
                     [dict(ROBOT, refYear=2023)], [ROBOT, ROBOT]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                trade._by_iso({"count": len(rows), "data": rows}, "847950", 2024)
        with self.assertRaises(ValueError):
            trade._by_iso({"count": 2, "data": [ROBOT]}, "847950", 2024)
        with patch.object(trade, "LIMIT", 1), self.assertRaises(ValueError):
            trade._by_iso({"count": 1, "data": [ROBOT]}, "847950", 2024)


class OECDTests(unittest.TestCase):
    def test_latest_and_flags(self):
        result = oecd._latest(SHA, 2020, 2024)
        self.assertEqual(result["ESP"], (2024, 311.288, ""))
        self.assertEqual(result["CHL"], (2022, 25.689, "B,D"))

    def test_skip_missing_and_forecast(self):
        for replacement in (",,,,0", "311.288,,F,,0"):
            with self.subTest(replacement=replacement):
                payload = SHA.replace("311.288,,,,0", replacement)
                self.assertEqual(oecd._latest(payload, 2020, 2024)["ESP"], (2023, 306.483, ""))

    def test_reject_wrong_unit_function_period_and_incomplete_csv(self):
        for payload in (SHA.replace("HC52", "_T"), SHA.replace(",,,,0", ",,,,3"),
                        SHA.replace("2024", "2025"), "REF_AREA,OBS_VALUE\n"):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                oecd._latest(payload, 2020, 2024)


class DownloadTests(unittest.TestCase):
    def test_network_failure_has_no_retrieval_date(self):
        for module, args in [(wdi, (2020, 2024)), (trade, (["9021"], 2024)), (oecd, (2020, 2024))]:
            with self.subTest(module=module), self.assertLogs(level="WARNING"), \
                    patch.object(module, "_download", side_effect=OSError("sin conexión")):
                rows = module.fetch([{"iso3": "ESP"}], *args)
                self.assertTrue(rows)
                for row in rows:
                    self.assertEqual(row["status"], "error")
                    self.assertIsNone(row["value"])
                    self.assertIsNone(row["year"])
                    self.assertIsNone(row["retrieved"])
                    self.assertTrue(row["url"].startswith("https://"))
