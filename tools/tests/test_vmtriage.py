"""Run from the repo root:  python -m unittest discover -s tools/tests"""
import datetime as dt
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(__file__)
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))

from vmtriage import feeds, metrics, parsers, prioritise, tickets, views  # noqa: E402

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

    def test_nessus_summary_reads_and_skips_info(self):
        f = parsers.detect_and_read(os.path.join(FX, "nessus_summary_sample.csv"))
        self.assertEqual([x.raw_id for x in f], ["104722", "166555", "999999"])
        self.assertTrue(all(x.scanner == "Nessus" for x in f))
        self.assertEqual((f[0].ip, f[0].cvss, f[0].severity), ("10.20.2.4", 9.8, "Critical"))
        self.assertEqual(f[1].cves, ["CVE-2013-3900"])

    def test_nessus_summary_without_score_uses_bottom_of_band(self):
        f = parsers.detect_and_read(os.path.join(FX, "nessus_summary_sample.csv"))
        self.assertEqual(f[2].cvss, 7.0)

    def test_nessus_gets_cves_from_openvas_for_the_same_advisory(self):
        f = parsers.detect_and_read(os.path.join(FX, "nessus_summary_sample.csv"))
        ov = parsers.Finding("OpenVAS", "10.20.2.4", "", "general", "Debian: Security Advisory (DSA-4043-1)", 9.8,
                             "Critical", ["CVE-2017-14746"])
        parsers.fill_nessus_cves(f + [ov])
        self.assertEqual(f[0].cves, ["CVE-2017-14746"])
        self.assertEqual(f[2].cves, [])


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


class Tickets(unittest.TestCase):
    ASSETS = {ip: {"hostname": h, "business_unit": "Ops", "system_owner": "Owner", "criticality": "Medium"}
              for ip, h in (("10.0.0.1", "one"), ("10.0.0.2", "two"))}

    def build(self, *specs):
        fs = [parsers.Finding(sc, ip, "", "general", title, cvss, "High", package=pkg)
              for sc, ip, title, cvss, pkg in specs]
        rows = prioritise.enrich(fs, {}, {}, self.ASSETS, POLICY, dt.date(2026, 12, 28))
        groups = tickets.load_groups(os.path.join(ROOT, "config", "ticket-groups.json"))
        return (rows,) + tickets.build(rows, groups, self.ASSETS, "2026-12-28")

    def test_two_scanners_same_package_make_one_ticket_with_the_most_urgent_date(self):
        _, made, review = self.build(("Nessus", "10.0.0.1", "Debian DSA-1-1 : samba - security update", 5.0, "samba"),
                                     ("OpenVAS", "10.0.0.1", "Debian: Security Advisory (DSA-2-1)", 9.0, "samba"))
        self.assertEqual([(t["title"], t["tier"], t["deadline"], t["detected_by"], t["findings"]) for t in made],
                         [("Update samba", "P2", "2027-01-27", "Nessus+OpenVAS", 2)])
        self.assertEqual(review, [])

    def test_package_is_read_from_every_debian_title_style(self):
        path = os.path.join(FX, "nessus_summary_sample.csv")
        head = open(path, encoding="utf-8").readline()
        for title in ("Debian DSA-4043-1 : samba - security update", "Debian DLA-2534-1 : sudo security update",
                      "Debian DLA-3065-1 : linux - LTS security update"):
            with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as fh:
                fh.write(f"{head}10.0.0.1,High,7.0,-,-,1,{title}\n")
            self.assertEqual(parsers.detect_and_read(fh.name)[0].package, title.split(" : ")[1].split()[0])
            os.remove(fh.name)

    def test_a_later_clean_scan_replaces_the_older_one(self):
        head = "host,severity,cvss3,vpr,epss,plugin,name\n"
        with tempfile.TemporaryDirectory() as d:
            old, new = os.path.join(d, "old.csv"), os.path.join(d, "new.csv")
            with open(old, "w") as fh:
                fh.write(head + "10.0.0.1,High,7.0,-,-,1,A\n10.0.0.2,High,7.0,-,-,1,B\n")
            with open(new, "w") as fh:
                fh.write(head + "10.0.0.1,Info,N/A,-,-,2,Host up\n")
            self.assertEqual([f.title for f in parsers.latest_per_host([old, new])], ["B"])

    def test_same_fix_on_two_servers_makes_two_tickets(self):
        _, made, _ = self.build(("Nessus", "10.0.0.1", "SMB Signing not required", 5.3, ""),
                                ("Nessus", "10.0.0.2", "SMB Signing not required", 5.3, ""))
        self.assertEqual([t["hostname"] for t in made], ["one", "two"])

    def test_unknown_finding_goes_to_review_and_nothing_is_lost(self):
        rows, made, review = self.build(("Nessus", "10.0.0.1", "Something no rule covers", 5.0, ""),
                                        ("Nessus", "10.0.0.1", "SMB Signing not required", 5.3, ""))
        self.assertEqual([r["title"] for r in review], ["Something no rule covers"])
        self.assertEqual(sum(t["findings"] for t in made) + len(review), len(rows))

    def test_page_escapes_scanner_text(self):
        rows, made, _ = self.build(("Nessus", "10.0.0.1", "SMB Signing </script><b>x", 5.3, ""))
        page = views.render(rows, made, self.ASSETS, None, [], "2026-12-28", "Lab")
        self.assertNotIn("</script><b>", page)

    def test_analyst_rows_carry_the_scanner_severity(self):
        rows, made, _ = self.build(("Nessus", "10.0.0.1", "SMB Signing not required", 5.3, ""))
        page = views.render(rows, made, self.ASSETS, None, [], "2026-12-28", "Lab")
        self.assertIn('"T-001","","High"]', page)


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
