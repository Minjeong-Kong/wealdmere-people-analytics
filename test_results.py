"""Regression checks on public aggregates. Run with python -m unittest -v."""

import unittest
from pathlib import Path
import pandas as pd


def table(name):
    return pd.read_csv(Path(__file__).parent / "results" / (name + ".csv"), index_col=0)


class EvidenceTests(unittest.TestCase):
    def test_policy(self):
        estimates = table("policy_models")
        main = estimates.loc["All voluntary exits"]
        self.assertEqual(main.sites, 63)
        self.assertEqual(
            main[["rate_ratio", "low", "high"]].round(2).tolist(), [0.62, 0.52, 0.74]
        )
        placebos = estimates.filter(like="Placebo", axis=0)
        self.assertEqual(len(placebos), 3)
        self.assertTrue(placebos.p_value.gt(0.05).all())

    def test_scenario(self):
        scenarios = table("workload")
        full = scenarios.loc[1]
        self.assertAlmostEqual(full.model_implied_difference, 338, delta=1)
        self.assertAlmostEqual(full.decline_fraction_pay_hours, 0.90, places=2)
        self.assertAlmostEqual(
            scenarios.loc[0.5, "applications"] * 2, full.applications
        )

    def test_channel_denominators(self):
        ch = table("channel_intervals")
        self.assertEqual(ch["size"].sum(), 1407)
        self.assertTrue(((ch.low <= ch["mean"]) & (ch["mean"] <= ch.high)).all())
        self.assertEqual(ch.loc["Employee Referral", "sum"], 41)
        self.assertEqual(ch.loc["Job Board", "sum"], 307)

    def test_store_level_and_promotions(self):
        metrics = table("retention_checks").value
        self.assertEqual(metrics.stores, 55)
        self.assertAlmostEqual(metrics.pearson_r, -0.68, places=2)
        self.assertAlmostEqual(metrics.annualised_move_rate, 46 * 12 / 45174)

    def test_service_windows(self):
        windows = table("service_months")
        self.assertEqual(len(windows), 18)
        self.assertTrue(windows.eligible.is_monotonic_decreasing)
        self.assertTrue(windows.conditional_rate.between(0, 1).all())
        self.assertLessEqual(windows.conditional_rate.idxmax(), 4)
