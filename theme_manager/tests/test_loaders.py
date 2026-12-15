import json
import re
import unittest
from pathlib import Path

import frappe
from frappe.tests import IntegrationTestCase
from theme_manager.tests.helpers import clear_caches

from theme_manager.css import ThemeCss
from theme_manager.loaders import STYLES, loader_rules
from theme_manager.presets import PRESETS

THEME_JSON = Path(__file__).parent.parent / "theme_manager/doctype/theme/theme.json"


class TestLoaderRules(unittest.TestCase):
	def test_every_style_produces_balanced_css(self):
		for style in STYLES:
			with self.subTest(style=style):
				text = "\n".join(loader_rules(style))
				self.assertIn(".es-spinner", text)
				self.assertEqual(text.count("{"), text.count("}"))

	def test_blank_or_unknown_style_gives_nothing(self):
		for style in (None, "", "Disco", "ring; } body {"):
			self.assertEqual(loader_rules(style), [], style)

	def test_motion_only_runs_when_the_user_allows_it(self):
		for style in STYLES:
			text = "\n".join(loader_rules(style))
			for animation in re.findall(r"[^{};]*animation:\s*tm-[^;]*;", text):
				outside = text.split("prefers-reduced-motion: no-preference", 1)[0]
				self.assertNotIn(animation.strip(), outside, style)

	def test_animations_off_keeps_the_shape_and_drops_the_motion(self):
		for style in STYLES:
			text = "\n".join(loader_rules(style, animated=False))
			with self.subTest(style=style):
				self.assertIn(".es-spinner", text)
				self.assertNotIn("@keyframes", text)

	def test_the_field_offers_exactly_the_known_styles(self):
		fields = {f["fieldname"]: f for f in json.loads(THEME_JSON.read_text())["fields"]}
		self.assertEqual(fields["loader_style"]["options"].split("\n"), ["", *STYLES])

	def test_theme_css_includes_the_chosen_loader_only(self):
		css = ThemeCss({"primary_colour": "#2563EB", "loader_style": "Bars"}, allow_animations=True).build()
		self.assertIn("tm-bars", css)
		self.assertNotIn("tm-spin", css)
		self.assertNotIn(".es-spinner", ThemeCss({"primary_colour": "#2563EB"}).build())

	def test_every_prebuilt_theme_has_a_known_loader_except_classic(self):
		for preset in PRESETS:
			style = preset["config"].get("loader_style")
			with self.subTest(theme=preset["theme_code"]):
				if preset["theme_code"] == "erpnext_classic":
					self.assertIsNone(style)
				else:
					self.assertIn(style, STYLES)


class TestSetLoaderStyles(IntegrationTestCase):
	def tearDown(self):
		frappe.db.rollback()
		clear_caches()

	def test_fills_blanks_and_keeps_a_choice(self):
		from theme_manager.patches.set_loader_styles import execute

		frappe.db.set_value("Theme", "modern_light", "loader_style", "")
		frappe.db.set_value("Theme", "modern_dark", "loader_style", "Bars")
		execute()
		execute()
		self.assertEqual(frappe.db.get_value("Theme", "modern_light", "loader_style"), "Ring")
		self.assertEqual(frappe.db.get_value("Theme", "modern_dark", "loader_style"), "Bars")
