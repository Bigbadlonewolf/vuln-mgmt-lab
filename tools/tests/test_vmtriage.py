"""Run from the repo root:  python -m unittest discover -s tools/tests"""
import datetime as dt
import os
import sys
import unittest

HERE = os.path.dirname(__file__)
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))

from vmtriage import feeds, metrics, parsers, prioritise  # noqa: E402

FX = os.path.join(HERE, "fixtures")
POLICY = prioritise.load_policy(os.path.join(ROOT, "config", "policy.json"))
ASSETS = prioritise.load_assets(os.path.join(ROOT, "config", "assets.csv"))


class Parsers(unittest.TestCase):
    def test_openvas_reads_and_filters_qod(self):
        f = parsers.detect_and_read(os.path.join(FX, "openvas_sample.csv"))
        self.assertTrue(all(x.scanner == "OpenVAS" for x in f))
        ghost = [x for x in f if "Ghostcat" in x.title][0]
        self.assertIn("CVE-2020-1938", ghost.cves)
        self.assertEqual(ghost.port, "8009/tcp")

    def test_qualys_skips_header_and_information_gathered(self):
        f = parsers.detect_and_read(os.path.join(FX, "qualys_sample.csv"))
        self.assertTrue(all(x.scanner == "Qualys" for x in f))
        self.assertTrue(f, "expected findings")
        self.assertFalse([x for x in f if x.raw_id == ""])


class Prioritise(unittest.TestCase):
    def setUp(self):
        self.kev = feeds.load_kev(os.path.join(FX, "kev_sample.csv"))
        self.epss = feeds.load_epss_file(os.path.join(FX, "epss_sample.csv"))
        self.f = (parsers.detect_and_read(os.path.join(FX, "openvas_sample.csv")) +
                  parsers.detect_and_read(os.path.join(FX, "qualys_sample.csv")))
        self.rows = prioritise.enrich(self.f, self.kev, self.epss, ASSETS, POLICY, dt.date(2026, 11, 24))

    def test_kev_confirmed_is_p1_with_7_day_due(self):
        g = [r for r in self.rows if "Ghostcat" in r["title"]][0]
        self.assertEqual((g["kev"], g["tier"], g["due"]), ("Y", "P1", "2026-12-01"))

    def test_proven_backdoor_is_p1(self):
        b = [r for r in self.rows if "Ingreslock" in r["title"]][0]
        self.assertEqual((b["proven"], b["tier"]), ("Y", "P1"))

    def test_low_finding_stays_low(self):
        icmp = [r for r in self.rows if "ICMP Timestamp" in r["title"]][0]
        self.assertIn(icmp["tier"], ("P3", "P4"))

    def test_sorted_p1_first(self):
        tiers = [r["tier"] for r in self.rows]
        self.assertEqual(tiers, sorted(tiers, key=prioritise.TIER_ORDER.index))

    def test_owner_attached(self):
        self.assertTrue(all(r["business_unit"] == "Security Training" for r in self.rows))

    def test_high_criticality_moves_up_one_tier(self):
        self.assertEqual(prioritise.uplift("P3", "High", POLICY), "P2")
        self.assertEqual(prioritise.uplift("P1", "High", POLICY), "P1")
        self.assertEqual(prioritise.uplift("P3", "Low", POLICY), "P3")

    def test_version_only_kev_is_not_p1(self):
        f = parsers.Finding("Qualys", "10.10.10.100", "", "80/tcp", "Apache version match", 9.0, "Sev 4",
                            ["CVE-2020-1938"], confirmed=False)
        r = prioritise.enrich([f], self.kev, self.epss, ASSETS, POLICY, dt.date(2026, 11, 24))[0]
        self.assertEqual((r["kev"], r["tier"]), ("Y", "P2"))


class Metrics(unittest.TestCase):
    def test_matches_published_figures(self):
        t = metrics.load_tickets(os.path.join(ROOT, "data", "tickets.csv"))
        m = metrics.compute(t, dt.date(2026, 11, 27))
        self.assertEqual(m["mttr_days"], 1.6)
        self.assertEqual(m["mean_time_to_verified_close_days"], 2.4)
        self.assertEqual(m["deadline_compliance"], "10 of 10")
        self.assertEqual((m["exceptions"], m["reopened"], m["open_past_due"]), (1, 1, 0))


if __name__ == "__main__":
    unittest.main()
