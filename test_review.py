import json
import unittest
from pathlib import Path
from review import timeline


class Review(unittest.TestCase):
    def setUp(self):
        self.events = json.loads(Path(__file__).with_name("sample.json").read_text())["Records"]

    def test_out_of_order_and_duplicate(self):
        rows = list(timeline(self.events))
        self.assertEqual([r["id"] for r in rows], ["demo-3", "demo-2", "demo-1"])
        self.assertEqual(rows[0]["result"], "AccessDenied")
        self.assertEqual(rows[2]["action"], "DetachRolePolicy")

    def test_conflicting_duplicate(self):
        self.events[-1]["eventTime"] = "2026-04-10T09:00:00Z"
        with self.assertRaises(ValueError):
            list(timeline(self.events))

    def test_redacted_parameters(self):
        self.events[0]["requestParameters"] = None
        self.assertEqual(list(timeline(self.events))[-1]["role"], "unknown")

    def test_other_source(self):
        self.assertEqual(list(timeline([{"eventSource": "ec2.amazonaws.com"}])), [])

    def test_invalid_ids_cannot_collapse_unidentified_events(self):
        for value in (None, "", "  ", False, 42, [], {}):
            with self.subTest(eventID=value):
                event = dict(self.events[0], eventID=value)
                with self.assertRaisesRegex(ValueError, "eventID"):
                    list(timeline([event, event.copy()]))

    def test_missing_id_reports_original_record_position(self):
        event = self.events[0].copy()
        del event["eventID"]
        unrelated = {"eventSource": "iam.amazonaws.com", "eventName": "ListRoles"}
        with self.assertRaisesRegex(ValueError, "Record 3.*eventID"):
            list(timeline([unrelated, self.events[1], event]))
