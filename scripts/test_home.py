"""The home page's result blocks match the published boards and keep their caveats."""

import json
import unittest

import build_home as home


class HomeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = home.HOME.read_text()
        cls.v5 = json.loads(home.V5.read_text())
        cls.v4 = json.loads(home.V4.read_text())

    def test_results_are_current(self):
        self.assertEqual(home.render(self.page), self.page)

    def test_every_frontier_v5_run_is_drawn(self):
        block = home.frontier_v5(self.v5)
        self.assertEqual(block.count("<i></i>") + block.count('<i class="on"></i>') - 2, len(self.v5["cells"]))  # two more in the key
        self.assertEqual(block.count('<i class="on"></i>') - 1, sum(c["solved"] for c in self.v5["cells"]))

    def test_provisional_scores_say_so(self):
        early = json.loads(json.dumps(self.v5))
        for row in early["rows"]:
            row["provisional"] = True
        self.assertIn("the score is provisional", home.frontier_v5(early))
        for row in early["rows"]:
            row["provisional"] = False
        self.assertNotIn("the score is provisional", home.frontier_v5(early))

    def test_draft_data_is_refused(self):
        with self.assertRaises(SystemExit):
            home.frontier_v5({**self.v5, "draft": True})

    def test_cost_chart_uses_the_cheapest_level_that_passed_everything(self):
        block = home.frontier_v4(self.v4)
        for c in self.v4["columns"]:
            if c["passed"] == 23 and c["usd"] is not None:
                self.assertIn(c["model"], block)
        self.assertIn("do not compare it with Frontier v5", block)


if __name__ == "__main__":
    unittest.main()
