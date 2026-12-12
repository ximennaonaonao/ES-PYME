"""Comprobaciones previas a la publicación en GitHub Pages."""
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from mercados import model, pipeline, verify


class Coverage(unittest.TestCase):
    def setUp(self):
        self.obs = {"gdp": {"status": "ok", "value": 0},
                    "oecd": {"status": "missing", "value": None}}
        self.row = {"rank": 1}
        self.report = {
            "markets": {"FRA": {"obs": self.obs}},
            "profiles": {"general": {"weights": {"gdp": 1}, "rows": {"FRA": self.row}}},
        }

    def test_accept_zero_and_missing_context(self):
        verify.check_coverage(self.report)

    def test_reject_error_even_in_context(self):
        self.obs["oecd"]["status"] = "error"
        with self.assertRaisesRegex(ValueError, "Consulta fallida"):
            verify.check_coverage(self.report)

    def test_reject_empty_active_series(self):
        self.obs["gdp"] = {"status": "missing", "value": None}
        with self.assertRaisesRegex(ValueError, "Series activas vacías"):
            verify.check_coverage(self.report)

    def test_reject_no_destinations(self):
        self.row["rank"] = None
        with self.assertRaisesRegex(ValueError, "Sin destinos"):
            verify.check_coverage(self.report)


class Exports(unittest.TestCase):
    def test_regeneration_and_broken_csv(self):
        cfg = model.load_config(pipeline.ROOT / "config/model.yaml")
        markets = pipeline.read_markets(pipeline.ROOT / "config/markets.csv")
        report = pipeline.assemble(cfg, markets, pipeline.sources(cfg, markets, False))
        with TemporaryDirectory() as temp:
            docs = Path(temp)
            for name in ("index.html", "styles.css", "app.js", "atlas.svg"):
                shutil.copyfile(pipeline.ROOT / "docs" / name, docs / name)
            pipeline.write_report(report, docs)
            verify.check_exports(report, docs)
            (docs / "markets.csv").write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "markets.csv"):
                verify.check_exports(report, docs)
