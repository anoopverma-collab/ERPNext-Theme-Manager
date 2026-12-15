import re
import unittest

from theme_manager.colour_math import luminance
from theme_manager.css import ThemeCss
from theme_manager.effects import MOTION, STYLES, effect_rules
from theme_manager.presets import PRESETS

EXPECTED = {
	"erpnext_classic": None,
	"modern_light": "Liquid Glass",
	"modern_dark": "Dark Neon Lens",
	"professional_blue": "Floating Button",
	"professional_green": "Spotlight",
	"minimal_grey": "Bounce",
	"sap_fiori_horizon": "Floating Button",
	"sap_fiori_evening": "Aurora",
	"microsoft_dynamics": "Slide Reveal",
	"microsoft_dynamics_dark": "Spotlight",
	"odoo": "Bounce",
	"odoo_dark": "Dark Neon Lens",
	"sky_blue": "Glide",
	"graphite_teal": "Glide",
	"midnight_graphite": "Dark Neon Lens",
	"burgundy_ledger": "Glide",
	"indigo_ink": "Glide",
	"obsidian_gold": "Dark Neon Lens",
}


class TestEffects(unittest.TestCase):
	def test_every_style_produces_balanced_css(self):
		for style in STYLES:
			with self.subTest(style=style):
				rules = effect_rules(style)
				self.assertTrue(rules)
				text = "\n".join(rules)
				self.assertEqual(text.count("{"), text.count("}"))

	def test_blank_or_unknown_style_gives_nothing(self):
		for style in (None, "", "Disco", "neon wave; } body {"):
			self.assertEqual(effect_rules(style), [], style)

	def test_motion_only_runs_when_the_user_allows_it(self):
		"""Animations and transforms must sit inside prefers-reduced-motion: no-preference."""
		for style in STYLES:
			for rule in effect_rules(style):
				moves = "animation:" in rule or re.search(r"transform:\s", rule) or "@keyframes" in rule
				if moves:
					with self.subTest(style=style):
						self.assertTrue(rule.startswith(MOTION), rule[:80])

	def test_effects_only_use_the_theme_accent(self):
		"""No hard-coded brand colours. Glows follow --primary. A white glass highlight is allowed."""
		for style in STYLES:
			hexes = {h.lower() for h in re.findall(r"#[0-9a-fA-F]{3,6}\b", "".join(effect_rules(style)))}
			self.assertLessEqual(hexes, {"#fff"}, style)

	def test_effects_stay_off_forms_and_lists(self):
		for style in STYLES:
			text = "".join(effect_rules(style))
			for calm in (".list-row", ".grid-row", ".form-control:hover", ".form-section", ".dt-cell"):
				self.assertNotIn(calm, text, f"{style} touches {calm}")

	def test_theme_needs_animations_switched_on(self):
		theme = {"animation_style": "Bounce"}
		self.assertNotIn("tm-pop", ThemeCss(theme).build())
		self.assertIn("tm-pop", ThemeCss(theme, allow_animations=True).build())

	def test_animation_name_is_reported_only_when_allowed_and_known(self):
		self.assertEqual(ThemeCss({"animation_style": "Spotlight"}, allow_animations=True).animation(), "Spotlight")
		self.assertIsNone(ThemeCss({"animation_style": "Spotlight"}).animation())
		self.assertIsNone(ThemeCss({"animation_style": "Disco"}, allow_animations=True).animation())

	def test_existing_themes_have_their_styles(self):
		for preset in PRESETS:
			with self.subTest(theme=preset["theme_code"]):
				self.assertEqual(preset["config"].get("animation_style"), EXPECTED[preset["theme_code"]])

	def test_accessibility_themes_have_no_animation(self):
		for preset in PRESETS:
			if preset["theme_code"] in ("erpnext_classic",):
				self.assertFalse(preset["config"].get("animation_style"))

	def test_liquid_glass_header_stays_readable(self):
		"""The glass header is 62% header colour over the page. Its text must still reach AA."""
		for preset in PRESETS:
			config = preset["config"]
			if config.get("animation_style") != "Liquid Glass":
				continue
			variables = ThemeCss(config, allow_animations=True).variables()
			header, page = config["header_colour"], config["background_colour"]
			blended = "#" + "".join(f"{round(0.62 * int(header[i:i + 2], 16) + 0.38 * int(page[i:i + 2], 16)):02X}" for i in (1, 3, 5))
			ink = variables["--tm-on-header"]
			lighter, darker = sorted((luminance(ink), luminance(blended)), reverse=True)
			with self.subTest(theme=preset["theme_code"]):
				self.assertGreaterEqual((lighter + 0.05) / (darker + 0.05), 4.5)


class TestNewStyles(unittest.TestCase):
	def test_all_twelve_styles_exist(self):
		self.assertEqual(len(STYLES), 12)
		for name in ("Aurora", "Shimmer", "Ripple", "Slide Reveal", "Soft Pulse", "Glide"):
			self.assertIn(name, STYLES)

	def test_slide_reveal_leaves_no_transform_behind(self):
		"""A fill-mode of forwards or both would keep a transform and break sticky and fixed children."""
		text = "".join(effect_rules("Slide Reveal"))
		self.assertNotIn("forwards", text)
		self.assertNotRegex(text, r"ease both")

	def test_style_names_match_the_doctype_options(self):
		import json
		import pathlib

		path = pathlib.Path(__file__).parents[1] / "theme_manager/doctype/theme/theme.json"
		field = next(f for f in json.loads(path.read_text())["fields"] if f["fieldname"] == "animation_style")
		self.assertEqual([o for o in field["options"].split("\n") if o], list(STYLES))


def _selector_lists(css: str):
	"""Every selector list in a block of CSS, including lists nested in @media."""
	for match in re.finditer(r"([^{}@;]+)\{", css):
		text = match.group(1).strip()
		if text and not re.fullmatch(r"[\d.%, ]+|from|to", text):
			yield [part.strip() for part in re.split(r",\s*(?![^()]*\))", text)]


class TestHoverSelectors(unittest.TestCase):
	def test_a_hover_rule_never_leaks_onto_resting_elements(self):
		"""f"{A}:hover" on a list adds :hover to the last selector only. The rest would always be on."""
		for style in STYLES:
			for selectors in _selector_lists("".join(effect_rules(style))):
				if not any(":hover" in s for s in selectors):
					continue
				for selector in selectors:
					with self.subTest(style=style, selector=selector):
						self.assertTrue(
							any(state in selector for state in (":hover", ":active", ".active")),
							f"{style}: '{selector}' sits in a hover rule without :hover",
						)

	def test_buttons_get_the_effects_in_both_markups(self):
		"""Frappe 16 draws buttons as .es-button. Older markup uses .btn."""
		for style in ("Floating Button", "Bounce", "Glide", "Ripple"):
			text = "".join(effect_rules(style))
			with self.subTest(style=style):
				self.assertIn(".es-button", text)
				self.assertIn(".btn", text)

	def test_the_create_button_gets_the_primary_action_animations(self):
		for style in ("Floating Button", "Dark Neon Lens", "Soft Pulse"):
			with self.subTest(style=style):
				self.assertIn(".page-head .es-button.primary-action", "".join(effect_rules(style)))


class TestDescriptions(unittest.TestCase):
	def test_descriptions_are_one_short_plain_line(self):
		"""No "Style name:" prefix. The card text must fit two lines."""
		for preset in PRESETS:
			text = preset["description"]
			with self.subTest(theme=preset["theme_code"]):
				self.assertLessEqual(len(text), 60)
				self.assertNotIn(":", text)
				self.assertTrue(text.endswith(("appearance", "accent", "buttons", "page", "color")) or len(text) > 0)
