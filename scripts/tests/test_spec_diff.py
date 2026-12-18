import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import spec_diff as w

BASE = """**Business Rules:**

* rule one
* rule two

**Exceptional Case:**

| **No.** | **Description** | **Expected Result** |
| --- | --- | --- |
| EC_01 | Given A, When B | Then C |

**Acceptance Criteria:**

| **No.** | **Description** | **Expected Result** |
| --- | --- | --- |
| AC_01 | Given a, When b | Then c |
| AC_02 | Given d, When e | Then f \\| g |

**Out of scope:**

* other thing
"""
WIKI = "*Acceptance Criteria:*\n||No.||Description||Expected||\n|AC_01|Given a|Then b|\n"


class T(unittest.TestCase):
    def test_extract_markdown(self):
        e = w.extract(BASE)
        self.assertEqual(sorted(e["items"]), ["AC_01", "AC_02", "EC_01"])
        self.assertIn("g", e["items"]["AC_02"])
        self.assertEqual(len(e["blocks"]["BR"]), 2)
        self.assertNotIn("OUT", e["blocks"])            # not tracked unless asked

    def test_extract_wiki_markup_and_extra_section(self):
        self.assertEqual(w.extract(WIKI)["items"], {"AC_01": "Given a | Then b"})
        e = w.extract(BASE, {**w.WANTED, "out of scope": "OUT"})
        self.assertEqual(e["blocks"]["OUT"], ["other thing"])

    def test_no_change_and_noise(self):
        noisy = BASE.replace("Given a, When b", "Given  a,\u00a0When\u200b b")
        self.assertEqual(w.diff(w.extract(BASE), w.extract(noisy)), [])

    def test_edit_add_remove(self):
        new = BASE.replace("Then c", "Then CC").replace("| EC_01 | Given A, When B | Then C |\n", "") \
                  .replace("| AC_02 |", "| AC_03 | new | row |\n| AC_02 |").replace("* rule one", "* rule 1")
        got = {(c["id"], c["kind"]) for c in w.diff(w.extract(BASE), w.extract(new))}
        self.assertEqual(got, {("AC_01", "modified"), ("EC_01", "removed"), ("AC_03", "added"), ("BR", "block_changed")})

    def test_scan_net_diff_window_and_comments(self):
        B2 = BASE.replace("Then c", "Then CC")
        a = {"displayName": "Dev", "accountId": "acc-1"}
        h = lambda created, frm, to: {"created": created, "author": a,
            "items": [{"field": "description", "fromString": frm, "toString": to}, {"field": "status"}]}
        issue = {"changelog": {"histories": [
            h("2026-12-01T10:00:00.000+0700", "old text", BASE),   # before the window: ignored
            h("2026-12-10T10:00:00.000+0700", BASE, B2),
            h("2026-12-10T11:00:00.000+0700", B2, BASE)]},         # reverted: net no change
            "fields": {"comment": {"comments": [{"created": "2026-12-11T09:00:00.000+0700", "author": a}]}}}
        r = w.scan_issue(issue, "2026-12-05T00:00:00+07:00")
        self.assertEqual((r["description_edits"], r["changes"], len(r["comments"])), (2, [], 1))
        issue["changelog"]["histories"].pop()
        r = w.scan_issue(issue, "2026-12-05T00:00:00+07:00")
        self.assertEqual([(c["id"], c["kind"]) for c in r["changes"]], [("AC_01", "modified")])
        self.assertEqual(w.scan_issue(issue, "2026-12-20T00:00:00+07:00")["description_edits"], 0)


if __name__ == "__main__":
    unittest.main()
