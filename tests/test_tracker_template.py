import unittest
from pathlib import Path

from jinja2 import Environment


class CitizenTrackerTemplateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        template_path = (
            Path(__file__).resolve().parents[1]
            / "app"
            / "templates"
            / "citizen"
            / "tracker.html"
        )
        cls.template = template_path.read_text(encoding="utf-8")

    def test_tracker_template_parses_and_removes_static_recipe_list(self):
        Environment().parse(self.template)
        self.assertNotIn("tracker-meal-ideas", self.template)
        self.assertNotIn("for item in catalog_items", self.template)
        self.assertNotIn("data-food-catalog", self.template)
        self.assertNotIn("data-catalog-results", self.template)
        self.assertIn('value="recipe:{{ recipe.recipe_id }}"', self.template)

    def test_tracker_section_anchors_follow_the_requested_order(self):
        fasting_output = self.template.index(
            "{{ fasting_planner(fasting, selected_date, fasting_schedule_names) }}"
        )
        meal_section = self.template.index('id="record-meal"')
        water_section = self.template.index('id="water-tracker"')

        self.assertEqual(self.template.count('id="fasting-plan"'), 1)
        self.assertEqual(self.template.count('id="record-meal"'), 1)
        self.assertEqual(self.template.count('id="water-tracker"'), 1)
        self.assertLess(fasting_output, meal_section)
        self.assertLess(meal_section, water_section)
        self.assertIn('href="#fasting-plan"', self.template)
        self.assertIn('href="#record-meal"', self.template)
        self.assertIn('href="#water-tracker"', self.template)


if __name__ == "__main__":
    unittest.main()
