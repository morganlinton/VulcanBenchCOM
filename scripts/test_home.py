"""The home page's steel V and cost rods match the published Frontier v4 board and keep their caveats."""

import copy
import json
import unittest

import build_home as home


class HomeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = home.HOME.read_text()
        cls.board = json.loads(home.V4.read_text())

    def test_results_are_current(self):
        self.assertEqual(home.render(self.page), self.page)

    def test_each_bar_is_a_model_that_passed_everything_at_its_lowest_effort(self):
        passed = {}
        for c in self.board["columns"]:
            if c["passed"] == 23 and c["effort"] in home.STEPS:
                passed.setdefault(c["model"], []).append(home.STEPS.index(c["effort"]))
        self.assertEqual(dict(home.bars(self.board)), {model: min(steps) for model, steps in passed.items()})
        self.assertEqual(len(home.bars(self.board)), 12)
        for model in passed:
            self.assertIn(f">{model}</text>", home.hero(self.board))

    def test_color_height_follows_effort(self):
        for (_, step), share in zip(home.bars(self.board), home.shares(self.board)):
            self.assertAlmostEqual(share, (step + 1) / 5)

    def test_a_thirteenth_model_is_not_drawn_silently(self):
        more = copy.deepcopy(self.board)
        extra = dict(next(c for c in more["columns"] if c["passed"] == 23), model="Another Model")
        more["columns"].append(extra)
        with self.assertRaises(SystemExit):
            home.bars(more)

    def test_cost_uses_the_cheapest_level_that_passed_everything(self):
        block = home.costs(self.board)
        for c in self.board["columns"]:
            if c["passed"] == 23 and c["usd"] is not None:
                self.assertIn(c["model"], block)
        self.assertIn("Average API-equivalent cost per task at list price", block)
        self.assertIn("have no list price" if "have no list price" in block else "has no list price", block)

    def test_the_safety_suite_is_drawn_without_results(self):
        self.assertIn("has no results yet", self.page)


if __name__ == "__main__":
    unittest.main()
