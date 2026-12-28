import json
import unittest
from review import ROOT, review, batch

ROWS = json.loads((ROOT / "identities.json").read_text())


class Governance(unittest.TestCase):
    def test_join(self):
        self.assertEqual(review(ROWS[0])["propose"], ["payment.create", "staff"])

    def test_move_needs_second_snapshot(self):
        result = review(ROWS[1])
        self.assertTrue(result["conflict_if_added_first"])
        self.assertFalse(result["propose"])
        self.assertEqual(result["revoke"], ["payment.create"])
        fresh = dict(ROWS[1], current=["staff"])
        self.assertEqual(review(fresh)["propose"], ["payment.approve"])
        self.assertFalse(review(dict(fresh, current=["staff","payment.approve"]))["propose"])

    def test_leave_overrides_approval(self):
        r = review(dict(ROWS[5], event="leave"))
        self.assertTrue(r["disable"])
        self.assertFalse(r["propose"])
        self.assertEqual(len(r["revoke"]), 2)

    def test_existing_conflict(self):
        self.assertTrue(review(ROWS[3])["conflict_now"])
        self.assertEqual(review(ROWS[3])["revoke"], ["payment.approve"])

    def test_expiry(self):
        self.assertEqual(review(ROWS[4], 159)["decision"], "time_limited")
        self.assertEqual(review(ROWS[4], 160)["revoke"], ["vault.use"])
        self.assertEqual(review(ROWS[5], 119)["decision"], "outside_window")

    def test_invalid_approvals(self):
        for approval in [None, {"by":"owner-1","from":100,"until":181}, {"by":"unknown"}]:
            self.assertFalse(review(dict(ROWS[5], approval=approval))["propose"])
        self.assertEqual(review(dict(ROWS[5], id="owner-2"))["decision"], "self_approval")

    def test_conditions(self):
        for field in ["mfa", "managed"]:
            for val in [False, "true", None]:
                self.assertFalse(review(dict(ROWS[5], **{field:val}))["propose"])

    def test_unmapped(self):
        r = review(dict(ROWS[7], current=["legacy.export"]))
        self.assertEqual(r["review_unknown"], ["legacy.export"])
        self.assertFalse(r["propose"])

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            batch(ROWS+ROWS)
        with self.assertRaises(ValueError):
            review(dict(ROWS[0], role="unmapped"))

    def test_evidence(self):
        self.assertEqual(batch(ROWS), json.loads((ROOT / "decisions.json").read_text()))
