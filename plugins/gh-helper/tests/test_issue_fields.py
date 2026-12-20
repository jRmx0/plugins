import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "hooks"))
from issue_fields import find_gaps  # noqa: E402

BOARD = {"id": "B", "title": "Board", "url": "https://github.com/orgs/o/projects/1", "closed": False}
FIELDS = [
    {"name": "Status", "dataType": "SINGLE_SELECT", "options": [{"name": "Todo"}]},
    {"name": "Area", "dataType": "SINGLE_SELECT", "options": [{"name": "Docs"}]},
    {"name": "Title", "dataType": "TITLE"},
    {"name": "Effort", "dataType": "SINGLE_SELECT", "isIssueField": True},
]
PINNED = [{"name": "Priority", "options": [{"name": "High"}]}, {"name": "Effort", "options": []}]


def repo(itype=None, values=(), linked=()):
    return {"issueTypes": {"nodes": [{"name": "Task", "isEnabled": True},
                                     {"name": "Old", "isEnabled": False}]},
            "projectsV2": {"nodes": list(linked)},
            "issue": {"issueType": itype,
                      "issueFieldValues": {"nodes": [{"field": {"name": v}} for v in values]}}}


def item(*names):
    return {"fieldValues": {"nodes": [{"field": {"name": n}} for n in names] + [{}]}}


class FindGaps(unittest.TestCase):
    def test_complete(self):
        r = repo({"name": "Task", "pinnedFields": PINNED}, ["Priority", "Effort"], [BOARD])
        self.assertEqual(find_gaps(r, [(BOARD, FIELDS, item("Status", "Area", "Title"))]), [])

    def test_everything_empty(self):
        self.assertEqual(find_gaps(repo(linked=[BOARD]), [(BOARD, FIELDS, None)]), [
            "type: empty (options: Task)",
            'board "Board" (https://github.com/orgs/o/projects/1): issue is not on it; the repo is linked to it',
        ])

    def test_pinned_and_board_fields(self):
        r = repo({"name": "Task", "pinnedFields": PINNED}, ["Priority"])
        self.assertEqual(find_gaps(r, [(BOARD, FIELDS, item("Status"))]), [
            'issue field "Effort": empty',
            'board "Board" field "Area": empty (options: Docs)',
        ])

    def test_type_without_pins_and_repo_without_types(self):
        r = repo({"name": "Epic", "pinnedFields": []})
        r["issueTypes"]["nodes"] = []
        self.assertEqual(find_gaps(r, []), [])


if __name__ == "__main__":
    unittest.main()
