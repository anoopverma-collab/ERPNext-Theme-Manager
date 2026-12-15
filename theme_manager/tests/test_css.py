import unittest

from theme_manager.colour_math import luminance
from theme_manager.css import NUMBER_FIELDS, ThemeCss, find_blocked_css
from theme_manager.presets import PRESETS


class TestThemeCss(unittest.TestCase):
	def test_classic_theme_overrides_nothing(self):
		classic = next(p for p in PRESETS if p["theme_code"] == "erpnext_classic")
		self.assertEqual(ThemeCss(classic["config"]).build(), "")

	def test_colours_map_to_frappe_variables(self):
		variables = ThemeCss({"primary_colour": "#2563EB", "header_colour": "#FFFFFF"}).variables()
		self.assertEqual(variables["--primary"], "#2563EB")
		self.assertEqual(variables["--navbar-bg"], "#FFFFFF")

	def test_invalid_colour_is_dropped(self):
		variables = ThemeCss({"primary_colour": "red; } body { display: none"}).variables()
		self.assertNotIn("--primary", variables)

	def test_unknown_font_is_dropped(self):
		self.assertNotIn("--font-stack", ThemeCss({"font_family": "x; } a {"}).variables())

	def test_numbers_become_px(self):
		variables = ThemeCss({"sidebar_width": 240, "border_radius": 8}).variables()
		self.assertEqual(variables["--sidebar-width"], "240px")
		self.assertEqual(variables["--radius-md"], "10px")

	def test_zero_number_means_keep_standard(self):
		"""Frappe stores a blank number as 0, so 0 must not override anything."""
		zeros = {field: 0 for field in NUMBER_FIELDS}
		self.assertEqual(ThemeCss(zeros).build(), "")

	def test_square_buttons_do_not_need_a_zero_radius(self):
		self.assertEqual(ThemeCss({"button_shape": "Square"}).variables()["--tm-btn-radius"], "0px")

	def test_hidden_sidebar_adds_rule(self):
		css = ThemeCss({"sidebar_visibility": 0}).build()
		self.assertIn(".body-sidebar-container", css)

	def test_shown_sidebar_adds_no_rule(self):
		self.assertNotIn(".body-sidebar-container", ThemeCss({"sidebar_visibility": 1}).build())

	def test_custom_css_needs_permission_flag(self):
		theme = {"custom_css": ".x { color: red; }"}
		self.assertNotIn(".x", ThemeCss(theme).build())
		self.assertIn(".x", ThemeCss(theme, allow_custom_css=True).build())

	def test_blocked_css_tokens(self):
		for bad in ("@import url(x)", "a { background: url(javascript:x) }", "</style><script>"):
			self.assertIsNotNone(find_blocked_css(bad), bad)
		self.assertIsNone(find_blocked_css("a { color: red; }"))

	def test_every_preset_builds(self):
		for preset in PRESETS:
			ThemeCss(preset["config"]).build()

	def test_dark_theme_rebuilds_the_scale_tokens(self):
		dark = next(p for p in PRESETS if p["theme_code"] == "modern_dark")
		variables = ThemeCss(dark["config"]).variables()
		self.assertEqual(variables["--surface-elevation-1"], dark["config"]["content_background"])
		self.assertEqual(variables["--ink-gray-9"], dark["config"]["text_colour"])
		self.assertEqual(variables["color-scheme"], "dark")

	def test_page_body_is_tinted_and_cards_stay_on_content_colour(self):
		"""Island pages (workspaces) paint with --surface-base, so it must be the page colour."""
		for preset in PRESETS:
			config = preset["config"]
			if "background_colour" not in config:
				continue
			variables = ThemeCss(config).variables()
			with self.subTest(theme=preset["theme_code"]):
				self.assertEqual(variables["--surface-base"], config["background_colour"])
				self.assertEqual(variables["--surface-elevation-1"], config["content_background"])
				self.assertEqual(variables["--popover-bg"], config["content_background"])

	def test_workspace_body_shows_the_page_colour(self):
		"""Core paints the workspace body white (--fg-color). Found in the browser on /desk/buying."""
		css = ThemeCss({"text_colour": "#111111", "content_background": "#FFFFFF", "background_colour": "#EEF5F0"}).build()
		# No .frappe-card here: the workspace body does not carry that class.
		self.assertIn('[data-page-route="Workspaces"] .layout-main-section { background-color: var(--bg-color); }', css)
		self.assertIn('[data-page-route="Workspaces"] .widget { background-color: var(--fg-color); }', css)

	def test_form_background_only_touches_the_form(self):
		css = ThemeCss({"text_colour": "#111111", "content_background": "#FFFFFF", "form_background": "#F0F7F2"}).build()
		self.assertIn("--tm-form-bg: #F0F7F2", css)
		self.assertIn(".std-form-layout > .form-layout > .form-page { background-color: var(--tm-form-bg); }", css)
		# The tabs bar must stay on the content colour so the tabs stand out from the tinted body.
		self.assertNotIn(".form-tabs-list", css)
		# Cards and dialogs keep the content colour.
		self.assertIn("--card-bg: #FFFFFF", css)
		self.assertIn("--modal-bg: #FFFFFF", css)

	def test_light_presets_have_a_form_background_that_is_not_plain_white(self):
		for preset in PRESETS:
			config = preset["config"]
			if preset["theme_code"] in ("modern_light", "professional_blue", "professional_green", "minimal_grey"):
				with self.subTest(theme=preset["theme_code"]):
					self.assertTrue(config["form_background"])
					self.assertNotEqual(config["form_background"].upper(), "#FFFFFF")

	def test_no_form_rule_without_a_form_background(self):
		self.assertNotIn(".form-page", ThemeCss({"text_colour": "#111111", "content_background": "#FFFFFF"}).build())

	def test_invalid_form_background_is_dropped(self):
		self.assertNotIn("--tm-form-bg", ThemeCss({"form_background": "white; x"}).variables())

	def test_classic_adds_no_workspace_rules(self):
		self.assertNotIn("Workspaces", ThemeCss({}).build())

	def test_scheme_follows_the_palette(self):
		"""The desk pins its light/dark base to this, so it must match every preset."""
		dark = ("modern_dark", "sap_fiori_evening", "microsoft_dynamics_dark", "odoo_dark", "midnight_graphite", "obsidian_gold")
		for preset in PRESETS:
			code = preset["theme_code"]
			want = None if code == "erpnext_classic" else "dark" if code in dark else "light"
			with self.subTest(theme=preset["theme_code"]):
				self.assertEqual(ThemeCss(preset["config"]).scheme(), want)

	def test_light_theme_uses_light_color_scheme(self):
		light = next(p for p in PRESETS if p["theme_code"] == "modern_light")
		self.assertEqual(ThemeCss(light["config"]).variables()["color-scheme"], "light")

	def test_text_on_dark_header_is_white(self):
		variables = ThemeCss({"header_colour": "#1E3A8A"}).variables()
		self.assertEqual(variables["--tm-on-header"], "#FFFFFF")

	def test_text_on_light_header_is_dark(self):
		variables = ThemeCss({"header_colour": "#FFFFFF"}).variables()
		self.assertNotEqual(variables["--tm-on-header"], "#FFFFFF")

	def test_header_and_sidebar_text_are_rescoped(self):
		css = ThemeCss({"header_colour": "#1E3A8A", "sidebar_colour": "#E0E9FB"}).build()
		self.assertIn(".navbar {", css)
		self.assertIn(".body-sidebar {", css)

	def test_presets_are_readable(self):
		"""Text must reach WCAG AA (4.5:1) on every surface it sits on."""
		for preset in PRESETS:
			config = preset["config"]
			if "text_colour" not in config:
				continue
			variables = ThemeCss(config).variables()
			pairs = [
				(config["text_colour"], config["content_background"]),
				(config["text_colour"], config["background_colour"]),
				(config["secondary_text"], config["content_background"]),
				(config["secondary_text"], config["background_colour"]),
				(variables["--tm-on-header"], config["header_colour"]),
				(variables["--tm-on-sidebar"], config["sidebar_colour"]),
				(variables["--tm-on-primary"], config["button_colour"]),
			]
			if config.get("form_background"):
				pairs += [
					(config["text_colour"], config["form_background"]),
					(config["secondary_text"], config["form_background"]),
				]
			for ink, surface in pairs:
				with self.subTest(theme=preset["theme_code"], ink=ink, surface=surface):
					self.assertGreaterEqual(_contrast(ink, surface), 4.5)

	def test_presets_have_distinct_surfaces(self):
		"""Page, content and sidebar must not all be the same white."""
		for preset in PRESETS:
			config = preset["config"]
			if "background_colour" not in config:
				continue
			with self.subTest(theme=preset["theme_code"]):
				surfaces = {config["background_colour"], config["content_background"], config["sidebar_colour"]}
				self.assertEqual(len(surfaces), 3)


def _contrast(foreground: str, background: str) -> float:
	lighter, darker = sorted((luminance(foreground), luminance(background)), reverse=True)
	return (lighter + 0.05) / (darker + 0.05)


class TestSolidButton(unittest.TestCase):
	"""Frappe 16 draws Create and Save as solid es-buttons. The theme's Button Colour must reach them."""

	def test_solid_buttons_follow_the_button_colour(self):
		css = ThemeCss({"button_colour": "#0A6ED1", "primary_colour": "#0A6ED1"}).build()
		self.assertIn('.es-button[data-variant="solid"]', css)
		for variable in ("--bt-solid-bg:", "--bt-solid-bg-hover:", "--bt-solid-bg-active:", "--bt-solid-fg:"):
			self.assertIn(variable, css)

	def test_destructive_buttons_are_left_alone(self):
		css = ThemeCss({"button_colour": "#0A6ED1"}).build()
		self.assertIn(':not([data-theme="red"])', css)
		self.assertIn(":not(.btn-danger)", css)

	def test_classic_and_blank_themes_add_nothing(self):
		self.assertNotIn("--bt-solid", ThemeCss({}).build())

	def test_text_stays_readable_in_every_state(self):
		"""Hover and active mix the colour toward black. The ink must still reach AA on them."""
		from theme_manager.colour_math import contrast_ink

		for preset in PRESETS:
			config = preset["config"]
			colour = config.get("button_colour") or config.get("primary_colour")
			if not colour:
				continue
			ink = contrast_ink(colour)
			for name, share in (("rest", 100), ("hover", 86), ("active", 72)):
				blended = "#" + "".join(
					f"{round(share / 100 * int(colour[i : i + 2], 16)):02X}" for i in (1, 3, 5)
				)
				with self.subTest(theme=preset["theme_code"], state=name):
					self.assertGreaterEqual(_contrast(ink, blended), 4.5)


class TestMutedInkAndActiveRow(unittest.TestCase):
	def test_muted_ink_in_header_and_sidebar_stays_readable(self):
		"""The header and sidebar fade their text to 72%. That faded text must still reach AA."""
		for preset in PRESETS:
			config = preset["config"]
			if "header_colour" not in config:
				continue
			variables = ThemeCss(config).variables()
			for ink_var, field in (("--tm-on-header", "header_colour"), ("--tm-on-sidebar", "sidebar_colour")):
				ink, bg = variables[ink_var], config[field]
				faded = "#" + "".join(
					f"{round(0.72 * int(ink[i : i + 2], 16) + 0.28 * int(bg[i : i + 2], 16)):02X}" for i in (1, 3, 5)
				)
				with self.subTest(theme=preset["theme_code"], zone=field):
					self.assertGreaterEqual(_contrast(faded, bg), 4.5)

	def test_selected_sidebar_row_stays_visible_on_a_dark_sidebar_with_light_cards(self):
		css = ThemeCss({"sidebar_colour": "#36427F", "content_background": "#FFFFFF", "text_colour": "#000000"}).build()
		self.assertIn(".body-sidebar .active-sidebar {", css)

	def test_no_selected_row_rule_for_light_sidebars_or_dark_themes(self):
		light_bar = ThemeCss({"sidebar_colour": "#E5E9ED", "content_background": "#FFFFFF", "text_colour": "#000000"}).build()
		dark_theme = ThemeCss({"sidebar_colour": "#171C22", "content_background": "#1D232A", "text_colour": "#EAEFF3"}).build()
		self.assertNotIn(".body-sidebar .active-sidebar {", light_bar)
		self.assertNotIn(".body-sidebar .active-sidebar {", dark_theme)


class TestDarkStatusColours(unittest.TestCase):
	"""Found on the Purchase Order list: status dots and empty progress bars vanished on dark themes."""

	DARK = ("modern_dark", "sap_fiori_evening", "microsoft_dynamics_dark", "odoo_dark", "midnight_graphite", "obsidian_gold")

	def test_dark_themes_get_bright_status_dots_and_a_visible_track(self):
		for preset in PRESETS:
			if preset["theme_code"] in self.DARK:
				css = ThemeCss(preset["config"]).build()
				with self.subTest(theme=preset["theme_code"]):
					self.assertIn("--indicator-dot-green: var(--text-on-green)", css)
					self.assertIn('[data-theme="dark"] .progress {', css)

	def test_light_themes_and_classic_are_left_alone(self):
		for preset in PRESETS:
			if preset["theme_code"] not in self.DARK:
				with self.subTest(theme=preset["theme_code"]):
					self.assertNotIn("--indicator-dot", ThemeCss(preset["config"]).build())

	def test_every_indicator_color_is_covered(self):
		from theme_manager.status import INDICATORS

		for name in ("green", "orange", "red", "blue", "yellow", "gray", "purple", "light-blue", "amber"):
			self.assertIn(name, INDICATORS)


class TestLightPillText(unittest.TestCase):
	def test_weak_light_pills_get_darker_text_and_reach_aa(self):
		"""Frappe's blue, cyan, light-blue and amber pill text is below 4.5 to 1 on its fill."""
		from theme_manager.status import WEAK_LIGHT_PILLS

		light = next(p for p in PRESETS if p["theme_code"] == "modern_light")
		css = ThemeCss(light["config"]).build()
		for name in WEAK_LIGHT_PILLS:
			with self.subTest(pill=name):
				self.assertIn(f".indicator-pill.{name} {{ color: color-mix(", css)

	def test_classic_and_dark_themes_do_not_get_the_light_pill_rules(self):
		for code in ("erpnext_classic", "modern_dark"):
			preset = next(p for p in PRESETS if p["theme_code"] == code)
			self.assertNotIn(".indicator-pill.amber", ThemeCss(preset["config"]).build())
