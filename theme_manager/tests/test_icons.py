import json
import pathlib
import unittest

from theme_manager.colour_math import contrast_ratio
from theme_manager.css import CONFIG_FIELDS, ThemeCss
from theme_manager.effects import MOTION
from theme_manager.icons import MIN_CONTRAST, IconCss
from theme_manager.presets import PRESETS

BASE = {
	"header_colour": "#FFFFFF",
	"sidebar_colour": "#E5E9ED",
	"background_colour": "#F5F6F7",
	"content_background": "#FFFFFF",
	"primary_colour": "#0A6ED1",
}


def variables(**values):
	return IconCss({**BASE, **values}).variables()


class TestIconCss(unittest.TestCase):
	def test_blank_theme_changes_no_icon(self):
		self.assertEqual(IconCss({}).variables(), {})
		self.assertEqual(IconCss({}).rules({}), [])

	def test_size_and_weight_map_to_fixed_values(self):
		out = variables(icon_size="Large", icon_weight="Thin")
		self.assertEqual(out["--tm-icon-scale"], "1.2")
		self.assertEqual(out["--tm-icon-weight"], "1")
		self.assertNotIn("--tm-icon-scale", variables(icon_size="Default"))
		self.assertNotIn("--tm-icon-weight", variables(icon_weight="Normal"))

	def test_unknown_choice_is_ignored(self):
		self.assertEqual(variables(icon_size="Huge; } body {", icon_weight="999").keys() & {"--tm-icon-scale", "--tm-icon-weight"}, set())

	def test_readable_colour_is_used_on_light_surfaces(self):
		out = variables(icon_colour="#334155")
		self.assertEqual(out["--tm-icon-side"], "#334155")
		self.assertEqual(out["--tm-icon-page"], "#334155")

	def test_unreadable_colour_is_dropped_for_that_zone_only(self):
		"""A dark icon on a navy header is skipped. The same icon on the pale sidebar stays."""
		out = variables(icon_colour="#334155", header_colour="#1E3A8A")
		self.assertNotIn("--tm-icon-header", out)
		self.assertIn("--tm-icon-side", out)

	def test_every_kept_colour_reaches_the_minimum_contrast(self):
		for preset in PRESETS:
			config = preset["config"]
			out = IconCss(config).variables()
			zones = {"--tm-icon-header": ("header_colour",), "--tm-icon-side": ("sidebar_colour",), "--tm-icon-page": ("background_colour", "content_background")}
			for name, fields in zones.items():
				for field in fields:
					if name in out:
						with self.subTest(theme=preset["theme_code"], zone=name):
							self.assertGreaterEqual(contrast_ratio(out[name], config[field]), MIN_CONTRAST)

	def test_active_icon_defaults_to_the_primary_colour(self):
		self.assertEqual(variables()["--tm-icon-active"], "#0A6ED1")
		self.assertEqual(variables(active_icon_colour="#714B67")["--tm-icon-active"], "#714B67")

	def test_active_icon_that_is_hard_to_see_is_dropped(self):
		self.assertNotIn("--tm-icon-active", variables(active_icon_colour="#F0F0F0"))

	def test_non_hex_colour_never_reaches_the_css(self):
		out = variables(icon_colour="red; } body { display: none")
		self.assertNotIn("--tm-icon-page", out)

	def test_icons_inside_buttons_badges_and_alerts_follow_their_text(self):
		"""A button sets its own readable text color. A themed icon color must not override it."""
		rules = IconCss(BASE | {"icon_colour": "#334155"}).rules(variables(icon_colour="#334155"))
		own = next(r for r in rules if "currentColor" in r)
		for name in (".btn.btn", ".badge.badge", ".indicator-pill.indicator-pill", ".alert.alert", ".es-button.es-button", ".es-badge.es-badge"):
			self.assertIn(f"{name} .icon", own)
		self.assertIn("--icon-stroke: currentColor", own)
		# It must come after every zone rule, so it wins on a tie as well as on specificity.
		zones = [i for i, r in enumerate(rules) if "--tm-icon-page" in r or "--tm-icon-side" in r or "--tm-icon-header" in r]
		self.assertTrue(zones and rules.index(own) > max(zones))

	def test_no_own_ink_rule_when_no_icon_colour_is_set(self):
		self.assertEqual([r for r in IconCss({}).rules({}) if "currentColor" in r], [])

	def test_hover_motion_needs_an_animation_style_and_reduced_motion(self):
		self.assertEqual(IconCss(BASE).rules({}), [])
		rules = IconCss(BASE, "Bounce").rules({})
		moves = [r for r in rules if "transform: scale" in r]
		self.assertTrue(moves)
		self.assertTrue(all(r.startswith(MOTION) for r in moves))

	def test_glow_only_for_the_neon_styles(self):
		self.assertIn("drop-shadow", "".join(IconCss(BASE, "Dark Neon Lens").rules({})))
		self.assertNotIn("drop-shadow", "".join(IconCss(BASE, "Bounce").rules({})))

	def test_theme_css_includes_icon_rules(self):
		css = ThemeCss(BASE | {"icon_colour": "#334155", "icon_size": "Large"}).build()
		self.assertIn("--tm-icon-scale: 1.2", css)
		self.assertIn("svg.icon-sm", css)

	def test_doctype_has_the_four_icon_fields_in_step_with_css(self):
		path = pathlib.Path(__file__).parents[1] / "theme_manager/doctype/theme/theme.json"
		names = {f["fieldname"] for f in json.loads(path.read_text())["fields"]}
		for field in ("icon_colour", "active_icon_colour", "icon_size", "icon_weight"):
			self.assertIn(field, names)
			self.assertIn(field, CONFIG_FIELDS)
		js = (path.parent / "theme.js").read_text()
		for field in ("icon_colour", "active_icon_colour", "icon_size", "icon_weight"):
			self.assertIn(f'"{field}"', js)
