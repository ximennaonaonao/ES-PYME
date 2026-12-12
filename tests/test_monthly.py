"""Comprobaciones sin red para el cambio de año del panel."""
import unittest

from mercados.monthly import coverage, set_years


class MonthlyUpdates(unittest.TestCase):
    def test_require_the_whole_basket(self):
        rows = [
            {"iso3": "ESP", "key": "hs_9021", "status": "ok"},
            {"iso3": "FRA", "key": "hs_9021", "status": "missing"},
            {"iso3": "ESP", "key": "hs_8543", "status": "ok"},
            {"iso3": "FRA", "key": "hs_8543", "status": "ok"},
        ]
        self.assertEqual(coverage(rows, ["9021", "8543"], {"FRA", "ESP"}), 1)
        self.assertEqual(coverage(rows, ["9021", "8543"], {"FRA"}), 0)

    def test_years_preserve_comments_and_weights(self):
        original = "end: 2024 # WDI\ntrade_year: 2024\nweights: {gdp: 20}\n"
        self.assertEqual(set_years(original, 2026, 2025),
                         "end: 2026 # WDI\ntrade_year: 2025\nweights: {gdp: 20}\n")
        with self.assertRaises(ValueError):
            set_years("end: 2024\n", 2026, 2025)
