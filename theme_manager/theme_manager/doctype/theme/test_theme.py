import frappe

from theme_manager.presets import PRESETS
from frappe.tests import IntegrationTestCase

from theme_manager.api import ThemeService, drop_boot_cache


class TestTheme(IntegrationTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.start_from_clean_state()

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()
		# Rollback does not touch Redis, so drop what the test cached.
		self.clear_caches()

	def start_from_clean_state(self):
		"""The site may already have a default or a preference. Hide them inside this transaction."""
		frappe.db.set_single_value("Theme Manager Settings", "default_theme", None)
		frappe.db.delete("User Theme Preference", {"user": "Administrator"})
		self.clear_caches()

	def clear_caches(self):
		frappe.clear_document_cache("Theme Manager Settings", "Theme Manager Settings")
		drop_boot_cache()

	def make_theme(self, code="tm_test", **values):
		return frappe.get_doc(
			{"doctype": "Theme", "theme_name": code, "theme_code": code, "status": "Active", **values}
		).insert()

	def test_prebuilt_themes_are_seeded(self):
		self.assertTrue(frappe.db.exists("Theme", "erpnext_classic"))
		self.assertEqual(frappe.db.count("Theme", {"is_system": 1}), len(PRESETS))
		self.assertFalse(frappe.db.exists("Theme", "high_contrast"))

	def test_prebuilt_theme_cannot_be_edited_or_deleted(self):
		theme = frappe.get_doc("Theme", "modern_light")
		theme.primary_colour = "#000000"
		self.assertRaises(frappe.ValidationError, theme.save)
		self.assertRaises(frappe.ValidationError, theme.delete)

	def test_classic_theme_overrides_nothing(self):
		"""Classic is the standard look: no CSS, and no DocType defaults leaking in."""
		self.assertEqual(ThemeService().css_for("erpnext_classic"), "")

	def test_new_theme_starts_blank(self):
		theme = frappe.new_doc("Theme")
		for field in ("border_radius", "sidebar_width", "button_shape", "font_size"):
			self.assertFalse(theme.get(field), field)

	def test_bad_colour_is_rejected(self):
		self.assertRaises(frappe.ValidationError, self.make_theme, primary_colour="blue")

	def test_duplicate_leaves_source_unchanged(self):
		source = frappe.get_doc("Theme", "modern_light")
		name = source.duplicate("Copy Of Modern Light")
		copy = frappe.get_doc("Theme", name)
		self.assertEqual(copy.primary_colour, source.primary_colour)
		self.assertEqual(copy.base_theme, "modern_light")
		self.assertEqual(copy.status, "Active")
		self.assertFalse(copy.is_system)

	def test_apply_and_reset_user_theme(self):
		service = ThemeService()
		service.apply("modern_dark", "User")
		self.assertEqual(ThemeService().resolve_theme_name(), "modern_dark")
		ThemeService().reset("User")
		self.assertIsNone(ThemeService().resolve_theme_name())

	def test_user_preference_beats_organization_default(self):
		ThemeService().apply("modern_light", "Organization")
		ThemeService().apply("modern_dark", "User")
		self.assertEqual(ThemeService().resolve_theme_name(), "modern_dark")
		ThemeService().reset("User")
		self.assertEqual(ThemeService().resolve_theme_name(), "modern_light")

	def test_disabled_manager_restores_standard_look(self):
		ThemeService().apply("modern_dark", "User")
		frappe.db.set_single_value("Theme Manager Settings", "enable_theme_manager", 0)
		frappe.clear_document_cache("Theme Manager Settings", "Theme Manager Settings")
		self.assertEqual(ThemeService().payload()["css"], "")
