"""Pruebas del modelo y del informe sin consultas a Internet."""
import base64
import csv
import json
import math
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

import yaml

from mercados import model, pipeline


class Scores(unittest.TestCase):
    def test_midrank_handles_ties_zeros_and_missing(self):
        actual = model.percentiles(dict(a=0, b=2, c=2, d=3, e=None))
        self.assertEqual(actual, dict(a=0, b=50, c=50, d=100, e=None))
        self.assertEqual(model.percentiles(dict(a=2, b=2)), dict(a=50, b=50))
        self.assertEqual(model.percentiles(dict(a=2, b=None)), dict(a=None, b=None))

    def test_competition_ranking_and_reference(self):
        scores = model.classify({k: {"x": v} for k, v in
                                 dict(ESP=99, a=70, b=70, c=30, d=None).items()}, {"x": 1})
        self.assertEqual([s["rank"] for s in scores.values()], [None, 1, 1, 3, None])
        self.assertEqual(scores["ESP"]["score"], 99)
        self.assertIsNone(scores["d"]["score"])

    def test_normalization_and_active_criteria(self):
        self.assertEqual(model.normalized(dict(a=0, b=3, c=1)), dict(b=.75, c=.25))
        for bad in (0, -1, True, float("nan"), float("inf"), "100"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                model.normalized(dict(a=bad))

    def test_relative_change_and_renormalization(self):
        cols = {"a": dict(x=100, y=0), "b": dict(x=0, y=25), "c": dict(x=None, y=0)}
        base, events = model.evaluate(cols, dict(x=.2, y=.8))
        self.assertEqual(base["a"], dict(score=20, rank=1, best=1, worst=2))
        self.assertEqual(len(events), 4)
        minus, plus = events[:2]
        self.assertAlmostEqual(minus["weight"], .16 / .96)
        self.assertAlmostEqual(plus["weight"], .24 / 1.04)
        self.assertEqual(minus["rows"]["a"]["rank"], 2)
        self.assertEqual(plus["rows"]["a"]["rank"], 1)
        self.assertTrue(all(s["rows"]["c"]["score"] is None for s in events))

    def test_imports_changed_as_a_group(self):
        weights = {"gdp": .55, "hs_9021": .35, "hs_8543": .1}
        base, events = model.evaluate({"a": dict(gdp=0, hs_9021=100, hs_8543=0)}, weights)
        self.assertEqual(base["a"]["score"], 35)
        self.assertEqual(len(events), 8)
        self.assertEqual(events[-1]["key"], "imports")
        self.assertAlmostEqual(events[-1]["weight"], .54 / 1.09)
        self.assertAlmostEqual(events[-1]["rows"]["a"]["score"], 42 / 1.09)

    def test_bad_yaml_and_overlapping_codes(self):
        with self.assertRaises(ValueError):
            yaml.load("gdp: 20\ngdp: 25", Loader=model.UniqueLoader)
        with tempfile.TemporaryDirectory() as folder:
            f = Path(folder) / "model.yaml"
            f.write_text('''start: 2020
end: 2024
trade_year: 2024
profiles: {general: {}, sector: {}}
hs:
  "8479": {sector: sector, share: 1}
  "8479.50": {sector: sector, share: 1}
''', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "solapadas"):
                model.load_config(f)


class Reproduction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = model.load_config(pipeline.ROOT / "config/model.yaml")
        cls.markets = pipeline.read_markets(pipeline.ROOT / "config/markets.csv")
        cls.data = pipeline.sources(cls.cfg, cls.markets, False)
        cls.report = pipeline.assemble(cls.cfg, cls.markets, cls.data)

    def test_input_integrity(self):
        altered = dict(self.data)
        altered["trade"] = self.data["trade"] + self.data["trade"]
        with self.assertRaisesRegex(ValueError, "duplicado"):
            pipeline.assemble(self.cfg, self.markets, altered)
        altered["trade"] = []
        with self.assertRaisesRegex(ValueError, "faltan consultas"):
            pipeline.assemble(self.cfg, self.markets, altered)

    def test_only_complete_profiles_ranked(self):
        for profile in self.report["profiles"].values():
            weights = profile["weights"]
            self.assertAlmostEqual(sum(weights.values()), 1)
            for iso, r in profile["rows"].items():
                m = self.report["markets"][iso]
                available = all(m["pct"][key] is not None for key in weights)
                self.assertEqual(r["score"] is not None, available)
                self.assertEqual(r["rank"] is not None, available and iso != "ESP")
                self.assertEqual(r["imports"] is not None,
                                 all(m["obs"][k]["value"] is not None for k in profile["codes"]))
                if available:
                    expected = math.fsum(m["pct"][k] * w for k, w in weights.items())
                    self.assertAlmostEqual(r["score"], expected)
                if r["rank"] is not None:
                    ranks = [r["rank"]] + [s["rows"][iso]["rank"] for s in profile["scenarios"]]
                    self.assertEqual((r["best"], r["worst"]), (min(ranks), max(ranks)))

    def test_exports_and_each_trace(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            pipeline.write_report(self.report, folder)
            with (folder / "markets.csv").open(encoding="utf-8-sig", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), len(self.markets))
            for row in rows:
                for key, meta in self.report["meta"].items():
                    self.assertEqual(row[key + "_source_url"], meta["url"])
                    obs = self.report["markets"][row["iso3"]]["obs"][key]
                    self.assertEqual(row[key + "_retrieved"], obs["retrieved"] or "no consta")
                    if obs["status"] != "error":
                        date.fromisoformat(row[key + "_retrieved"])
                    if obs["status"] == "ok":
                        self.assertEqual(float(row[key]), obs["value"])
                        self.assertEqual(int(row[key + "_year"]), obs["year"])
                    else:
                        self.assertEqual(row[key], "no consta")
                        self.assertEqual(row[key + "_year"], "no consta")
            text = (folder / "data.js").read_text(encoding="utf-8")
            payload = json.loads(text.split(" = ", 1)[1].strip().rstrip(";"))
            charts = payload.pop("charts")
            self.assertEqual(payload, self.report)
            expected = sum(len(p["scenarios"]) for p in self.report["profiles"].values())
            with (folder / "sensitivity.csv").open(encoding="utf-8-sig", newline="") as stream:
                self.assertEqual(len(list(csv.DictReader(stream))), len(rows) * expected)
            for name in self.report["profiles"]:
                for graph in ("ranking.svg", "sensibilidad.svg"):
                    key = f"charts/{name}/{graph}"
                    ElementTree.parse(folder / key)
                    self.assertEqual(base64.b64decode(charts[key].split(",")[1]),
                                     (folder / key).read_bytes())

    def test_download_errors_preserve_previous_build(self):
        first = self.data["wdi"][0]
        failed = dict(first, status="error", value=None, year=None, retrieved=None)
        data = dict(self.data, wdi=[failed] + self.data["wdi"][1:])
        with patch.object(pipeline, "sources", return_value=data), \
                patch.object(pipeline, "write_report") as output, patch("builtins.print"):
            with self.assertRaisesRegex(ValueError, "Fallaron consultas"):
                pipeline.run(refresh=True)
            output.assert_not_called()


if __name__ == "__main__":
    unittest.main()
