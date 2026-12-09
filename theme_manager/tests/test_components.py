import unittest

from theme_manager.assets import font_face_rule, usable_font_url
from theme_manager.components import COMPONENTS, ComponentCss
from theme_manager.css import ThemeCss


class TestComponentCss(unittest.TestCase):
	def test_base_colours_and_radius(self):
		rows = [{"component_name": "Cards", "background_colour": "#FFFFFF", "border_colour": "#CCCCCC", "border_radius": 12}]
		(rule,) = ComponentCss(rows).rules()
		self.assertEqual(rule, ".frappe-card, .widget { background-color: #FFFFFF; border-color: #CCCCCC; border-radius: 12px; }")

	def test_state_styles_use_state_selectors(self):
		rows = [{"component_name": "Buttons", "hover_background": "#EEEEEE", "active_background": "#DDDDDD"}]
		rules = ComponentCss(rows).rules()
		self.assertIn(".btn.btn-default:hover { background-color: #EEEEEE; }", rules)
		self.assertIn(".btn.btn-default:active { background-color: #DDDDDD; }", rules)

	def test_state_is_ignored_when_component_has_none(self):
		rows = [{"component_name": "Dialogs", "hover_background": "#EEEEEE"}]
		self.assertEqual(ComponentCss(rows).rules(), [])

	def test_invalid_values_are_dropped(self):
		rows = [{"component_name": "Navbar", "background_colour": "red; } body { x", "border_radius": 999}]
		self.assertEqual(ComponentCss(rows).rules(), [])

	def test_unknown_component_is_ignored(self):
		self.assertEqual(ComponentCss([{"component_name": "Nope", "background_colour": "#FFFFFF"}]).rules(), [])

	def test_blank_rows_produce_nothing(self):
		self.assertEqual(ComponentCss(None).rules(), [])
		self.assertEqual(ComponentCss([{"component_name": "Forms"}]).rules(), [])

	def test_every_component_has_a_base_selector(self):
		for name, spec in COMPONENTS.items():
			self.assertTrue(spec["base"], name)

	def test_theme_css_includes_component_rules(self):
		theme = {"components": [{"component_name": "Dialogs", "background_colour": "#101010"}]}
		self.assertIn(".modal-content { background-color: #101010; }", ThemeCss(theme).build())


class TestCustomFont(unittest.TestCase):
	def test_only_plain_public_font_urls_are_usable(self):
		self.assertEqual(usable_font_url("/files/brand-font.woff2"), "/files/brand-font.woff2")
		for bad in (
			"/private/files/brand.woff2",
			"/files/brand.exe",
			'/files/a");}body{x:y;/*.woff2',
			"/files/my font.woff2",
			"/files/../x.woff2",
			"https://evil.test/a.woff2",
			"",
			None,
		):
			self.assertIsNone(usable_font_url(bad), bad)

	def test_font_face_rule(self):
		self.assertIn('src: url("/files/a.woff2")', font_face_rule("/files/a.woff2"))

	def test_font_is_ignored_unless_allowed(self):
		theme = {"font_family": "Custom Font", "custom_font": "/files/a.woff2"}
		self.assertNotIn("@font-face", ThemeCss(theme).build())
		css = ThemeCss(theme, allow_custom_fonts=True).build()
		self.assertIn("@font-face", css)
		self.assertIn("--font-stack", css)

	def test_custom_font_family_without_file_changes_nothing(self):
		self.assertEqual(ThemeCss({"font_family": "Custom Font"}, allow_custom_fonts=True).build(), "")
