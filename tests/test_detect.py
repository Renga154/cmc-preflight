import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cmc_brief.detect import detect  # noqa: E402

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class TestDetect(unittest.TestCase):
    def setUp(self):
        self.listings = json.loads((EXAMPLES / "mock_listings.json").read_text())["data"]

    def test_flags_big_mover(self):
        kinds = {(a.symbol, a.kind) for a in detect(self.listings)}
        self.assertIn(("EMOON", "price_move_24h"), kinds)
        self.assertIn(("EMOON", "volume_intensity"), kinds)

    def test_quiet_asset_not_flagged(self):
        flagged = {a.symbol for a in detect(self.listings)}
        self.assertNotIn("BTC", flagged)

    def test_sorted_by_score(self):
        scores = [a.score for a in detect(self.listings)]
        self.assertEqual(scores, sorted(scores, reverse=True))


def _asset(i, sym, p24, p1=0.1, p7=1.0, vol_ratio=0.05, price=100.0):
    mcap = 1_000_000_000.0
    return {"id": 1000 + i, "name": sym.title(), "symbol": sym,
            "quote": {"USD": {"price": price, "percent_change_1h": p1,
                              "percent_change_24h": p24, "percent_change_7d": p7,
                              "volume_24h": vol_ratio * mcap, "market_cap": mcap}}}


class TestRobustZ(unittest.TestCase):
    def setUp(self):
        # 11 quiet assets + 1 violent outlier -> z mode (>= 8 assets)
        self.listings = [_asset(i, f"C{i}", 0.5 + 0.2 * (i % 5)) for i in range(11)]
        self.listings.append(_asset(99, "MOON", 30.0))

    def test_outlier_flagged_with_receipt(self):
        out = detect(self.listings, as_of="2026-12-04T00:00:00.000Z")
        self.assertTrue(out)
        top = out[0]
        self.assertEqual(top.symbol, "MOON")
        self.assertEqual(top.kind, "price_move_24h")
        self.assertEqual(top.receipt_id, "A-001")
        self.assertEqual(top.endpoint, "/v1/cryptocurrency/listings/latest")
        self.assertEqual(top.as_of, "2026-12-04T00:00:00.000Z")
        self.assertIn("robust z", top.rule)
        self.assertIn("percent_change_24h", top.inputs)
        self.assertEqual(top.asset_id, 1099)

    def test_receipt_ids_unique_and_sequential(self):
        out = detect(self.listings)
        ids = [a.receipt_id for a in out]
        self.assertEqual(ids, [f"A-{i:03d}" for i in range(1, len(ids) + 1)])

    def test_quiet_assets_not_flagged(self):
        flagged = {a.symbol for a in detect(self.listings)}
        self.assertNotIn("C0", flagged)
        self.assertNotIn("C3", flagged)

    def test_mad_zero_fallback(self):
        listings = [_asset(i, f"S{i}", 1.0) for i in range(10)]
        listings.append(_asset(50, "SPIKE", 50.0))
        listings.append(_asset(51, "NEAR", 2.0))
        flagged = {a.symbol for a in detect(listings)}
        self.assertIn("SPIKE", flagged)
        self.assertNotIn("NEAR", flagged)

    def test_identical_universe_flags_nothing(self):
        listings = [_asset(i, f"S{i}", 1.0) for i in range(12)]
        self.assertEqual(detect(listings), [])


class TestEscalation(unittest.TestCase):
    def setUp(self):
        self.listings = json.loads((EXAMPLES / "mock_listings.json").read_text())["data"]

    def test_mock_notice_escalates_gate(self):
        import os
        os.environ.pop("CMC_API_KEY", None)
        os.environ.pop("CMC_KEYLESS", None)
        from cmc_brief.escalate import escalate_top
        from cmc_brief.gate import gate
        anomalies = detect(self.listings)
        esc = escalate_top(anomalies)
        self.assertEqual(esc.status, "notice_found")
        self.assertEqual(esc.symbol, "EMOON")
        self.assertEqual(esc.receipt_id, anomalies[0].receipt_id)
        fg = {"value": 74, "value_classification": "Greed"}
        self.assertEqual(gate(fg, anomalies).verdict, "ALLOW")
        v = gate(fg, anomalies, escalation=esc)
        self.assertEqual(v.verdict, "CAUTION")
        self.assertIn("NOTICE_ESCALATION", v.reason_codes)

    def test_no_asset_id_is_unavailable_not_crash(self):
        from cmc_brief.detect import Anomaly
        from cmc_brief.escalate import escalate_top
        esc = escalate_top([Anomaly("X", "X", "price_move_24h", 9.0, "d")])
        self.assertEqual(esc.status, "unavailable")

    def test_empty_anomalies_skipped(self):
        from cmc_brief.escalate import escalate_top
        self.assertEqual(escalate_top([]).status, "skipped")


class TestHtml(unittest.TestCase):
    def test_html_brief_same_content(self):
        import os
        os.environ.pop("CMC_API_KEY", None)
        os.environ.pop("CMC_KEYLESS", None)
        from cmc_brief.client import fetch_all
        from cmc_brief.render_html import render_html
        result = fetch_all()
        anomalies = detect(result.data["listings"])
        doc = render_html(result, anomalies)
        self.assertIn("MOCK DATA", doc)
        self.assertIn("A-001", doc)
        self.assertIn("Agent Gate: NOT_VERIFIABLE", doc)  # mock data can never ALLOW
        self.assertIn("Evidence", doc)
        self.assertTrue(doc.startswith("<!DOCTYPE html>"))


if __name__ == "__main__":
    unittest.main()


class TestGate(unittest.TestCase):
    def test_extreme_fear_plus_severe_move_halts(self):
        from cmc_brief.gate import gate
        from cmc_brief.detect import Anomaly
        v = gate({"value": 5, "value_classification": "Extreme fear"},
                 [Anomaly("ZEC", "Zcash", "price_move_24h", 30.4, "x")])
        self.assertEqual(v.verdict, "HALT_RISK")
        self.assertEqual(v.max_position_scale, 0.0)

    def test_calm_market_allows(self):
        from cmc_brief.gate import gate
        v = gate({"value": 50, "value_classification": "Neutral"}, [])
        self.assertEqual(v.verdict, "ALLOW")
