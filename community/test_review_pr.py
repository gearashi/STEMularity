"""Run with python -I -B community/test_review_pr.py. No mutable or network fixtures."""
from contextlib import nullcontext
import csv
import importlib.util
import io
import json
from pathlib import Path
import stat
from types import SimpleNamespace
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("review_preflight", HERE / "review_pr.py")
pr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pr)
INBOX = HERE / "fixtures" / "inbox"
CATALOGUE = HERE / "fixtures" / "catalogue.csv"
EXPECTED = "contributions/example.odd-sums/practice.json"
INVALID = pr.kit.Invalid


class ReviewTests(unittest.TestCase):
    def test_offline_fixture(self):
        before = (INBOX / EXPECTED).read_bytes()
        file_hash, digest = pr.inspect(INBOX, EXPECTED, CATALOGUE)
        self.assertEqual(pr.inspect(INBOX, EXPECTED), (file_hash, digest))
        self.assertEqual(len(file_hash), 64)
        self.assertEqual(digest, pr.kit.digest(json.loads(before)))
        self.assertEqual((INBOX / EXPECTED).read_bytes(), before)

    def test_reject_mismatched_name_and_directory_case(self):
        for name in ("different.json", "Practice.json", "practice.JSON"):
            with self.assertRaises(INVALID):
                pr.inspect(INBOX, EXPECTED.replace("practice.json", name))
        with self.assertRaises(INVALID):
            pr.inspect(INBOX, EXPECTED.replace("example", "Example"))

    def test_path_format(self):
        for path in ("../" + EXPECTED, EXPECTED + ".exe", EXPECTED + ":data", "/" + EXPECTED,
                     EXPECTED.replace("practice", "x.exe"), EXPECTED.replace("practice", "nul"),
                     EXPECTED.replace("/", "\\"), "contributions/../practice.json"):
            with self.assertRaises(INVALID):
                pr.inspect(INBOX, path)
        with self.assertRaises(INVALID):
            pr.local_path("//not-a-real-share/inbox")

    def test_extra_entry_at_each_level(self):
        scan = pr.os.scandir
        for level in (INBOX, INBOX / "contributions", (INBOX / EXPECTED).parent):
            def extra(path):
                if path == level:
                    with scan(path) as entries:
                        return nullcontext(iter([*entries, SimpleNamespace(name=".unrelated-file")]))
                return scan(path)

            with patch.object(pr.os, "scandir", side_effect=extra):
                with self.assertRaises(INVALID):
                    pr.inspect(INBOX, EXPECTED)

    def test_filenames_only_one_subtree(self):
        with self.assertRaises(INVALID):
            pr.inspect(HERE / "fixtures", EXPECTED)

    def test_reject_link_reparse_hardlink_and_special(self):
        for mode, count, flags in [(stat.S_IFLNK, 1, 0), (stat.S_IFREG, 2, 0),
                                   (stat.S_IFREG, 1, stat.FILE_ATTRIBUTE_REPARSE_POINT),
                                   (stat.S_IFSOCK, 1, 0), (stat.S_IFIFO, 1, 0)]:
            with self.assertRaises(INVALID):
                pr.regular(SimpleNamespace(st_mode=mode, st_nlink=count, st_file_attributes=flags))
        with self.assertRaises(INVALID):
            pr.regular(SimpleNamespace(st_mode=stat.S_IFDIR, st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT),
                       directory=True)

    def test_reject_link_before_read(self):
        fake = SimpleNamespace(st_mode=stat.S_IFLNK)
        with patch.object(Path, "lstat", return_value=fake), patch.object(pr.os, "open") as opening:
            with self.assertRaises(INVALID):
                pr.inspect(INBOX, EXPECTED)
            opening.assert_not_called()

    def test_posix_executable(self):
        with patch.object(pr.os, "name", "posix"), self.assertRaises(INVALID):
            pr.regular(SimpleNamespace(st_mode=stat.S_IFREG | 0o100, st_nlink=1))

    def test_changed_snapshot(self):
        before = pr.inspect_tree(INBOX, EXPECTED)
        with patch.object(pr, "inspect_tree", side_effect=[before, (*before[:2], ())]):
            with self.assertRaises(INVALID):
                pr.inspect(INBOX, EXPECTED)

    def test_inbox_id_or_status_mismatch(self):
        for field in ("id", "stage"):
            data = json.loads((INBOX / EXPECTED).read_bytes())
            if field == "id":
                data["problem"]["id"] = "another"
            else:
                data["stage"] = "draft"
            with patch.object(pr, "read_one", return_value=(json.dumps(data).encode(), "example.odd-sums")):
                with self.assertRaises(INVALID):
                    pr.inspect(INBOX, EXPECTED)

    def test_catalogue_ambiguity_absence_and_deferrals(self):
        problem = dict(id="one", title="Allowed")
        for source in ("wrong,columns\none,Allowed", "id,name\none,Other",
                       "id,name\ntwo,Allowed", "id,name\none,Allowed\none,Allowed",
                       "id,name,deferred\none,Allowed,yes", "id,id,name\none,one,Allowed"):
            with self.assertRaises(INVALID):
                pr.verify_catalogue(csv.DictReader(io.StringIO(source)), problem)

    def test_csv_formula_escape(self):
        pr.verify_catalogue(csv.DictReader(io.StringIO("id,name\none,'-Problem")),
                            dict(id="one", title="-Problem"))


if __name__ == "__main__":
    unittest.main()
