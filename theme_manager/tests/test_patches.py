import frappe
from frappe.tests import IntegrationTestCase

from theme_manager.patches.set_animations_default import SETTINGS, execute
from theme_manager.tests.helpers import clear_caches

FIELD = "allow_animations"


def stored_value():
	singles = frappe.qb.DocType("Singles")
	rows = frappe.qb.from_(singles).select(singles.value).where((singles.doctype == SETTINGS) & (singles.field == FIELD)).run()
	return rows[0][0] if rows else None


def forget_value():
	"""Make the field look as it does on a site that installed before it existed."""
	singles = frappe.qb.DocType("Singles")
	frappe.qb.from_(singles).delete().where((singles.doctype == SETTINGS) & (singles.field == FIELD)).run()
	clear_caches()


class TestSetAnimationsDefault(IntegrationTestCase):
	def tearDown(self):
		frappe.db.rollback()
		clear_caches()

	def test_sets_the_default_when_nothing_was_ever_stored(self):
		forget_value()
		self.assertIsNone(stored_value())
		execute()
		self.assertEqual(stored_value(), "1")

	def test_never_overwrites_a_choice_to_turn_it_off(self):
		"""get_single_value returns 0 for 'never stored' and for 'stored as 0'. The patch must tell them apart."""
		frappe.db.set_single_value(SETTINGS, FIELD, 0)
		clear_caches()
		execute()
		self.assertEqual(stored_value(), "0")

	def test_running_twice_changes_nothing(self):
		forget_value()
		execute()
		execute()
		self.assertEqual(stored_value(), "1")


class TestAddEnterpriseThemes(IntegrationTestCase):
	def tearDown(self):
		frappe.db.rollback()
		clear_caches()

	def test_adds_new_themes_and_removes_unused_high_contrast(self):
		from theme_manager.patches import add_enterprise_themes as patch

		frappe.get_doc({"doctype": "Theme", "theme_name": "High Contrast", "theme_code": "high_contrast", "status": "Draft", "is_system": 1}).insert(ignore_permissions=True)
		patch.execute()
		self.assertFalse(frappe.db.exists("Theme", "high_contrast"))
		for code in ("sap_fiori_horizon", "microsoft_dynamics", "odoo_dark"):
			self.assertTrue(frappe.db.exists("Theme", code), code)

	def test_keeps_high_contrast_while_someone_uses_it(self):
		from theme_manager.patches import add_enterprise_themes as patch

		frappe.get_doc({"doctype": "Theme", "theme_name": "High Contrast", "theme_code": "high_contrast", "status": "Draft"}).insert(ignore_permissions=True)
		frappe.db.set_single_value("Theme Manager Settings", "default_theme", "high_contrast")
		patch.execute()
		self.assertTrue(frappe.db.exists("Theme", "high_contrast"))


class TestPrefixPrebuiltThemeNames(IntegrationTestCase):
	def tearDown(self):
		frappe.db.rollback()
		clear_caches()

	def test_every_prebuilt_name_starts_with_the_prefix(self):
		from theme_manager.presets import PRESETS

		for preset in PRESETS:
			self.assertTrue(preset["theme_name"].startswith("AURI - 0") or preset["theme_code"] == "erpnext_classic", preset["theme_name"])

	def test_patch_numbers_an_old_name_and_keeps_the_code(self):
		from theme_manager.patches.number_prebuilt_theme_names import execute as rename

		frappe.db.set_value("Theme", "modern_dark", {"theme_name": "Auriga IT - Modern Dark", "description": "old"})
		rename()
		self.assertEqual(frappe.db.get_value("Theme", "modern_dark", "theme_name"), "AURI - 002")
		self.assertEqual(frappe.db.get_value("Theme", "modern_dark", "description"), "Dark navy desk with a soft blue accent")

	def test_rename_patch_replaces_the_old_name_and_keeps_the_code(self):
		from theme_manager.patches.rename_themes_to_auri import execute as rename

		frappe.db.set_value("Theme", "modern_dark", "theme_name", "Auriga IT 002")
		rename()
		self.assertEqual(frappe.db.get_value("Theme", "modern_dark", "theme_name"), "AURI - 002")

	def test_names_are_unique_and_in_order(self):
		from theme_manager.presets import PRESETS

		names = [p["theme_name"] for p in PRESETS if p["theme_code"] != "erpnext_classic"]
		self.assertEqual(names, [f"AURI - {i:03d}" for i in range(1, len(PRESETS))])

	def test_classic_keeps_its_standard_name(self):
		from theme_manager.presets import PRESETS

		self.assertEqual(PRESETS[0]["theme_name"], "ERPNext Classic")


class TestRemoveColourThemes(IntegrationTestCase):
	def tearDown(self):
		frappe.db.rollback()
		clear_caches()

	def _bring_back(self, code: str, name: str):
		if not frappe.db.exists("Theme", code):
			frappe.get_doc({"doctype": "Theme", "theme_name": name, "theme_code": code, "status": "Active", "is_system": 1}).insert(ignore_permissions=True)

	def test_removes_the_four_themes_and_keeps_the_rest(self):
		from theme_manager.patches.remove_colour_themes import REMOVED, execute

		for code in REMOVED:
			self._bring_back(code, code)
		execute()
		for code in REMOVED:
			self.assertFalse(frappe.db.exists("Theme", code), code)
		self.assertTrue(frappe.db.exists("Theme", "modern_dark"))
		self.assertTrue(frappe.db.exists("Theme", "erpnext_classic"))

	def test_a_user_of_a_removed_theme_moves_to_the_closest_one(self):
		from theme_manager.patches.remove_colour_themes import execute

		self._bring_back("deep_teal", "Old Deep Teal")
		self._bring_back("periwinkle", "Old Periwinkle")
		frappe.db.delete("User Theme Preference", {"user": "Administrator"})
		frappe.get_doc({"doctype": "User Theme Preference", "user": "Administrator", "selected_theme": "deep_teal"}).insert(ignore_permissions=True)
		frappe.db.set_single_value("Theme Manager Settings", "default_theme", "periwinkle")
		execute()
		self.assertEqual(frappe.db.get_value("User Theme Preference", {"user": "Administrator"}, "selected_theme"), "modern_dark")
		self.assertEqual(frappe.db.get_single_value("Theme Manager Settings", "default_theme"), "modern_light")

	def test_running_twice_changes_nothing(self):
		from theme_manager.patches.remove_colour_themes import execute

		execute()
		execute()


class TestRewriteThemeDescriptions(IntegrationTestCase):
	def tearDown(self):
		frappe.db.rollback()
		clear_caches()

	def test_old_descriptions_become_plain_and_own_themes_are_left_alone(self):
		from theme_manager.patches.rewrite_theme_descriptions import execute
		from theme_manager.tests.helpers import make_theme

		frappe.db.set_value("Theme", "odoo", "description", "Odoo: Light style with a plum navbar and a soft grey page")
		make_theme("tm_own_text", description="My own words")
		execute()
		self.assertEqual(frappe.db.get_value("Theme", "odoo", "description"), "Light desk with a plum header and a soft grey page")
		self.assertEqual(frappe.db.get_value("Theme", "tm_own_text", "description"), "My own words")


class TestAddSkyBlueTheme(IntegrationTestCase):
	def tearDown(self):
		frappe.db.rollback()
		clear_caches()

	def test_patch_adds_the_theme_once_and_leaves_the_rest(self):
		from theme_manager.patches.add_sky_blue_theme import execute

		if frappe.db.exists("Theme", "sky_blue"):
			# Pre-built themes refuse deletion. Unlock it inside this transaction, which rolls back.
			frappe.db.set_value("Theme", "sky_blue", {"is_system": 0, "is_default": 0})
			frappe.delete_doc("Theme", "sky_blue", force=True, ignore_permissions=True)
		before = frappe.db.count("Theme")
		execute()
		execute()
		self.assertEqual(frappe.db.count("Theme"), before + 1)
		theme = frappe.get_doc("Theme", "sky_blue")
		self.assertEqual((theme.theme_name, theme.status, theme.is_system), ("AURI - 012", "Active", 1))


class TestAddPremiumThemes(IntegrationTestCase):
	def tearDown(self):
		frappe.db.rollback()
		clear_caches()

	def test_adds_five_themes_once_and_keeps_text_readable(self):
		from theme_manager.colour_math import contrast_ratio
		from theme_manager.patches.add_premium_themes import execute
		from theme_manager.presets_premium import PREMIUM_PRESETS

		execute()
		execute()
		self.assertEqual([p["theme_name"] for p in PREMIUM_PRESETS], [f"AURI - {i:03d}" for i in range(13, 18)])
		for preset in PREMIUM_PRESETS:
			theme = frappe.get_doc("Theme", preset["theme_code"])
			self.assertEqual((theme.status, theme.is_system), ("Active", 1))
			for surface in ("content_background", "background_colour", "sidebar_colour"):
				self.assertGreaterEqual(contrast_ratio(theme.text_colour, theme.get(surface)), 4.5, preset["theme_name"])
