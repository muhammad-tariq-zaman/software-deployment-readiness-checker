import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unittest
from main import check

def row(package, version="1.0", hosts=10, tested="yes", rollback="yes",
        signed="yes", approved="yes"):
    return {"package": package, "version": version,
            "target_hosts": str(hosts), "tested": tested,
            "rollback_plan": rollback, "signed": signed,
            "change_approved": approved}

class TestSoftwareDeploymentReadinessChecker(unittest.TestCase):
    def test_fully_ready_scores_100(self):
        r, _ = check([row("App")])
        self.assertEqual((r[0]["score"], r[0]["verdict"]), (100, "READY"))

    def test_missing_signature_is_conditional(self):
        r, _ = check([row("App", signed="no")])
        self.assertEqual((r[0]["score"], r[0]["verdict"]), (80, "CONDITIONAL"))
        self.assertEqual(r[0]["missing"], ["signed package"])

    def test_untested_and_no_rollback_is_not_ready(self):
        r, _ = check([row("App", tested="no", rollback="no")])
        self.assertEqual((r[0]["score"], r[0]["verdict"]), (50, "NOT READY"))

    def test_zero_hosts_loses_10_points(self):
        r, _ = check([row("App", hosts=0)])
        self.assertEqual(r[0]["score"], 90)
        self.assertIn("target hosts", r[0]["missing"])

    def test_sorted_highest_score_first(self):
        r, _ = check([row("Low", tested="no", rollback="no", signed="no",
                          approved="no"),
                      row("High")])
        self.assertEqual([p["package"] for p in r], ["High", "Low"])

    def test_invalid_row_is_skipped(self):
        r, skipped = check([row("App"), {"package": "Bad",
                                         "version": "1.0",
                                         "target_hosts": "many",
                                         "tested": "yes",
                                         "rollback_plan": "yes",
                                         "signed": "yes",
                                         "change_approved": "yes"}])
        self.assertEqual((len(r), skipped), (1, 1))

    def test_empty_input(self):
        self.assertEqual(check([]), ([], 0))

if __name__ == "__main__":
    unittest.main()
