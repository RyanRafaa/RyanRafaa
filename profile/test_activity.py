import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

import generate_activity as activity


class ActivityTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(activity.CACHE.read_text(encoding="utf-8"))

    def test_official_total_and_dates(self):
        activity.validate(self.data)
        self.assertEqual(sum(day["contributionCount"] for day in self.data["days"]),
                         self.data["last_year"])

    def test_partial_week_keeps_real_weekdays(self):
        data = {"start": "2024-02-28", "days": [
            {"date": "2024-02-28"}, {"date": "2024-02-29"},
            {"date": "2024-03-01"}, {"date": "2024-03-02"}, {"date": "2024-03-03"}]}
        cells, weeks = activity.grid(data)
        self.assertEqual([(c["week"], c["weekday"]) for c in cells],
                         [(0, 3), (0, 4), (0, 5), (0, 6), (1, 0)])
        self.assertEqual(weeks, 2)

    def test_missing_day_or_wrong_total_is_rejected(self):
        for change in ("missing-day", "wrong-total"):
            data = deepcopy(self.data)
            if change == "missing-day":
                del data["days"][2]
            else:
                data["last_year"] += 1
            with self.subTest(change=change), self.assertRaises(ValueError):
                activity.validate(data)

    def test_both_rendered_maps_preserve_every_source_cell(self):
        expected = {day["date"]: (str(day["contributionCount"]), str(day["level"]))
                    for day in self.data["days"]}
        with tempfile.TemporaryDirectory() as directory, patch.object(activity, "ROOT", Path(directory)):
            activity.write_heatmap(self.data)
            activity.write_3d(self.data)
            for filename in ("heatmap.svg", "heatmap-3d.svg"):
                root = ET.parse(Path(directory) / filename).getroot()
                cells = [node for node in root.iter() if node.get("data-date")]
                self.assertEqual(len(cells), len(expected))
                actual = {node.get("data-date"): (node.get("data-count"), node.get("data-level"))
                          for node in cells}
                self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
