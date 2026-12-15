import json
import pathlib
import unittest

DOCTYPES = pathlib.Path(__file__).parents[1] / "theme_manager" / "doctype"
LINK_FIELDS = {
	"theme_manager_settings": "default_theme",
	"theme_assignment": "theme",
	"user_theme_preference": "selected_theme",
	"theme": "base_theme",
}


class TestDoctypeEntries(unittest.TestCase):
	def test_preference_has_no_new_entry(self):
		"""The API creates preferences. Nobody adds one by hand."""
		data = json.loads((DOCTYPES / "user_theme_preference" / "user_theme_preference.json").read_text())
		self.assertEqual(data.get("in_create"), 1)

	def test_theme_list_sorts_by_creation_so_classic_comes_first(self):
		"""Classic is seeded first, then the others in order. A new theme goes to the end."""
		data = json.loads((DOCTYPES / "theme" / "theme.json").read_text())
		self.assertEqual((data["sort_field"], data["sort_order"]), ("creation", "ASC"))

	def test_apply_to_everyone_says_that_personal_choices_stay(self):
		for path in (DOCTYPES.parent / "page" / "theme_manager" / "theme_manager.js", DOCTYPES / "theme" / "theme.js"):
			with self.subTest(file=path.name):
				self.assertIn("Users who chose their own theme keep it.", path.read_text())

	def test_open_tabs_listen_for_theme_changes(self):
		root = DOCTYPES.parents[1]
		loader = (root / "public" / "js" / "theme_loader.js").read_text()
		self.assertIn('frappe.realtime.on("theme_manager_changed"', loader)
		self.assertIn("theme_manager.api.get_active_theme", loader)
		# The endpoint allows GET only. xcall sends POST and is refused.
		self.assertIn('type: "GET"', loader)
		self.assertNotIn('xcall("theme_manager.api.get_active_theme"', loader)
		self.assertIn("theme_manager.loader.refresh()", (DOCTYPES / "theme" / "theme.js").read_text())

	def test_desk_files_ship_as_hashed_bundles_so_the_browser_never_keeps_a_stale_copy(self):
		root = DOCTYPES.parents[1]
		hooks = (root / "hooks.py").read_text()
		self.assertIn('app_include_js = "theme_manager.bundle.js"', hooks)
		self.assertIn('app_include_css = "theme_manager.bundle.css"', hooks)
		self.assertNotIn("/assets/theme_manager/js/theme_loader.js", hooks)
		self.assertIn("theme_loader.js", (root / "public" / "js" / "theme_manager.bundle.js").read_text())
		# The CSS bundle holds the styles itself. An @import cannot be found when Frappe builds from a temp copy.
		css = (root / "public" / "css" / "theme_manager.bundle.css").read_text()
		self.assertNotIn("@import", css)
		self.assertIn(".tm-preview", css)

	def test_the_app_ships_an_apps_screen_icon(self):
		"""A site that draws the apps screen from Desktop Icon rows shows only apps that ship one."""
		root = DOCTYPES.parents[1]
		icon = json.loads((root / "desktop_icon" / "theme_manager.json").read_text())
		self.assertEqual((icon["doctype"], icon["icon_type"], icon["app"], icon["standard"]), ("Desktop Icon", "App", "theme_manager", 1))
		self.assertEqual(icon["link"], "/desk/theme-manager")
		self.assertEqual(icon["logo_url"], "/assets/theme_manager/images/theme_manager_logo_v2.png")
		self.assertEqual(icon["roles"], [], "no role gate: access follows the page permissions")

	def test_the_library_shows_four_columns_and_full_descriptions(self):
		css = (DOCTYPES.parents[1] / "public" / "css" / "theme_manager.bundle.css").read_text()
		self.assertIn("grid-template-columns: repeat(4, minmax(0, 1fr));", css)
		self.assertIn("@media (min-width: 1200px)", css)
		card_desc = css[css.index(".tm-card-desc {"):].split("}")[0]
		self.assertNotIn("line-clamp", card_desc, "a description must not be cut off")

	def test_the_form_adds_the_live_preview_only_once(self):
		"""refresh runs after every save. Without a guard, each save added another Live Preview section."""
		script = (DOCTYPES / "theme" / "theme.js").read_text()
		start = script.index("setup_preview(frm) {")
		body = script[start : script.index("update_preview(frm)", start)]
		self.assertIn("frm.tm_preview", body.split("add_section")[0], "setup_preview must check for an existing preview first")

	def test_theme_links_cannot_create_a_theme(self):
		"""Themes are made in the Theme form. A link field must only pick one."""
		for folder, field in LINK_FIELDS.items():
			with self.subTest(doctype=folder):
				script = (DOCTYPES / folder / f"{folder}.js").read_text()
				self.assertIn(f'"{field}", "only_select", true', script)


class TestAppIcon(unittest.TestCase):
	def test_the_icon_file_ships_with_the_app_and_the_hooks_point_to_it(self):
		import struct

		root = pathlib.Path(__file__).parents[1]
		# The name carries a version. Frappe serves images with a 12 hour cache, so a new file needs a new name.
		icon = root / "public" / "images" / "theme_manager_logo_v2.png"
		data = icon.read_bytes()
		self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
		width, height = struct.unpack(">II", data[16:24])
		self.assertEqual(width, height, "an app icon is square")
		hooks = (root / "hooks.py").read_text()
		self.assertIn("/assets/theme_manager/images/theme_manager_logo_v2.png", hooks)
		self.assertIn("add_to_apps_screen", hooks)
