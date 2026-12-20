"""Run with python -I -B community/test_validate.py. All fixtures are local and inert."""
import csv
import importlib.util
import io
import json
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("community_validate", HERE / "validate.py")
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


class ContributionTests(unittest.TestCase):
    def setUp(self):
        self.a = v.load(HERE / "example.json")
        self.b = v.load(HERE / "starter.json")

    def reject(self, data=None):
        with self.assertRaises(v.Invalid):
            v.validate(self.a if data is None else data)

    def checked(self):
        self.a["stage"] = "checked"
        self.a["reviews"] = [dict(reviewer="second-reader", date="2026-12-19",
                                  verdict="pass", findings="Synthetic test fixture only.",
                                  digest=v.digest(self.a))]

    def test_starter_and_example(self):
        self.assertEqual(len(v.validate(self.b)), 64)
        self.assertEqual(v.digest(self.a), v.validate(self.a))

    def test_small_search_or_fetch_only(self):
        self.b.update(contributor="public-alias", stage="submitted")
        self.b["problem"]["statement"] = "Does the scope include zero?"
        self.reject(self.b)
        self.b["searches"] = self.a["searches"]
        v.validate(self.b)
        self.b["searches"] = []
        self.b["still_to_fetch"] = [dict(self.a["still_to_fetch"][0], needed_for=self.b["problem"]["id"])]
        v.validate(self.b)

    def test_duplicate_json_keys(self):
        with self.assertRaises(v.Invalid):
            json.loads('{"stage":"draft","stage":"checked"}', object_pairs_hook=v.unique_pairs)

    def test_unknown_fields(self):
        self.a["documents"][0]["private"] = True
        self.reject()

    def test_bad_dates(self):
        for d in ["2024-02-31", "2024-1-1", "9999-12-31"]:
            self.a["documents"][0]["date"] = d
            self.reject()

    def test_missing_or_duplicate_pages(self):
        d = self.a["documents"][0]
        d["notes"].pop()
        self.reject()
        d["notes"].append(d["notes"][0])
        self.reject()

    def test_book_scope_and_format(self):
        d = self.a["documents"][0]
        d["scope"] = "Chapters 3–4"
        v.validate(self.a)
        d["format"] = "txt"
        self.reject()

    def test_missing_citation_location(self):
        s = self.a["items"][0]["sources"][0]
        s["unit"] = 3
        self.reject()
        s["unit"] = 2
        s["doc"] = "demo-supplement"
        self.reject()

    def test_exact_integers(self):
        self.a["documents"][0]["notes"][0]["unit"] = True
        self.reject()

    def test_duplicates(self):
        self.a["documents"].append(self.a["documents"][0])
        self.reject()
        self.a["documents"].pop()
        self.a["items"][1]["id"] = self.a["items"][0]["id"]
        self.reject()

    def test_forward_edge_or_cycle(self):
        self.a["items"][0]["depends_on"] = ["demo.shift"]
        self.reject()
        self.a["items"][0]["depends_on"] = []
        self.a["items"][0]["parent"] = "demo.trials"
        self.reject()

    def test_claims_need_checks(self):
        self.a["items"][1]["checks"] = []
        self.reject()

    def test_route_target_and_stop(self):
        r = self.a["routes"][0]
        r["item"] = "missing"
        self.reject()
        r["item"] = self.a["problem"]["id"]
        r["stop"] = r["test"]
        self.reject()

    def test_checked_requires_pass(self):
        self.a["stage"] = "checked"
        self.reject()
        self.checked()
        v.validate(self.a)
        self.a["reviews"][0]["verdict"] = "revise"
        self.reject()

    def test_self_review(self):
        self.checked()
        self.a["reviews"][0]["reviewer"] = " Practice-Writer "
        self.reject()

    def test_edit_invalidates_review(self):
        self.checked()
        self.a["items"][0]["summary"] += " Changed."
        self.reject()

    def test_misplaced_fetch(self):
        r = self.a["still_to_fetch"][0]
        r["ref"] = "sample-1"
        self.reject()
        r["ref"] = "missing"
        r["save_as"] = "STF ../capture.pdf"
        self.reject()

    def test_unexpected_link(self):
        r = self.a["still_to_fetch"][0]
        r["source"] = "https://example.org/paper.pdf"
        self.reject()
        r["paywalled"] = "no"
        v.validate(self.a)
        for x in ["https://example.org/x?secret=dummy", "https://example.org@other.example/x",
                  "https://127.0.0.1/file", "https://arxiv.org/pdf/dummy"]:
            r["source"] = x
            self.reject()

    def test_private_and_unsafe_text(self):
        for x in ["password=EXAMPLE", "name@example.invalid", "<iframe>", "data://sample", "\u202e"]:
            self.a["problem"]["title"] = x
            self.reject()

    def test_safe_spreadsheet(self):
        self.a["searches"][0]["query"] = "  =1+1"
        log = v.render(self.a)["Search log.csv"]
        self.assertEqual(list(csv.reader(io.StringIO(log)))[1][1], "'  =1+1")

    def test_projection_keeps_decisions_pending(self):
        claim = self.a["items"][1]
        claim["status"] = "proved"
        self.reject()
        claim["basis"] = "Synthetic proposal for testing only."
        self.checked()
        output = v.render(self.a)
        preview = json.loads(output["proposal-preview.json"])
        self.assertEqual(preview["proposal"], self.a)
        self.assertEqual(preview["projection"]["status"], "unknown")
        self.assertEqual(preview["projection"]["nodes"][2]["status"], "claimed")
        self.assertEqual(preview["projection"]["read"], [])
        self.assertIn("pending merge", output["Read ledger.csv"])
        self.assertIn("STF Odd", output["Still to fetch.csv"])

    def test_existing_folder_protected(self):
        with self.assertRaises(FileExistsError):
            v.write_preview(self.a, HERE)


if __name__ == "__main__":
    unittest.main()
