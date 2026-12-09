"""Role matrix from the FRD (Roles & Permissions sheet), tested with real users."""

import contextlib

import frappe
from frappe.tests import IntegrationTestCase

from theme_manager.api import ThemeService
from theme_manager.tests.helpers import clean_state, clear_caches, make_theme, make_user

DESIGNER = "tm_designer@example.com"
ADMIN = "tm_admin@example.com"
PLAIN = "tm_plain@example.com"


class TestPermissions(IntegrationTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		clean_state()
		make_user(DESIGNER, ["Theme Designer"])
		make_user(ADMIN, ["Theme Administrator"])
		make_user(PLAIN, [])

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()
		clear_caches()

	def test_designer_can_create_a_draft(self):
		frappe.set_user(DESIGNER)
		theme = make_theme("tm_draft", status="Draft")
		self.assertEqual(theme.owner, DESIGNER)

	def test_designer_cannot_activate(self):
		frappe.set_user(DESIGNER)
		self.assertRaises(frappe.PermissionError, make_theme, "tm_active")  # status Active

	def test_designer_cannot_edit_someone_elses_theme(self):
		theme = make_theme("tm_others")
		frappe.set_user(DESIGNER)
		doc = frappe.get_doc("Theme", theme.name)
		doc.description = "changed"
		self.assertRaises(frappe.PermissionError, doc.save)

	def test_designer_cannot_delete(self):
		frappe.set_user(DESIGNER)
		theme = make_theme("tm_nodelete", status="Draft")
		self.assertRaises(frappe.PermissionError, theme.delete)

	def test_designer_cannot_save_custom_css(self):
		"""Custom CSS sits at permlevel 1, so a designer's value must never be stored."""
		frappe.db.set_single_value("Theme Manager Settings", "allow_custom_css", 1)
		frappe.clear_document_cache("Theme Manager Settings", "Theme Manager Settings")
		frappe.set_user(DESIGNER)
		name = None
		with contextlib.suppress(frappe.PermissionError):
			name = make_theme("tm_css", status="Draft", custom_css="a { color: red; }").name
		if name:
			self.assertFalse(frappe.db.get_value("Theme", name, "custom_css"))

	def test_theme_administrator_can_activate_but_not_delete(self):
		frappe.set_user(ADMIN)
		theme = make_theme("tm_by_admin")  # Active
		self.assertEqual(theme.status, "Active")
		self.assertRaises(frappe.PermissionError, theme.delete)

	def test_plain_user_cannot_create_a_theme(self):
		frappe.set_user(PLAIN)
		self.assertRaises(frappe.PermissionError, make_theme, "tm_plain", status="Draft")

	def test_plain_user_can_apply_a_personal_theme(self):
		frappe.set_user(PLAIN)
		ThemeService().apply("modern_dark", "User")
		self.assertEqual(ThemeService().resolve_theme_name(), "modern_dark")

	def test_plain_user_cannot_set_the_organization_theme(self):
		frappe.set_user(PLAIN)
		self.assertRaises(frappe.PermissionError, ThemeService().apply, "modern_dark", "Organization")
		self.assertRaises(frappe.PermissionError, ThemeService().reset, "Organization")

	def test_theme_administrator_can_set_the_organization_theme(self):
		frappe.set_user(ADMIN)
		ThemeService().apply("modern_light", "Organization")
		frappe.set_user(PLAIN)
		self.assertEqual(ThemeService().resolve_theme_name(), "modern_light")

	def test_personal_themes_can_be_switched_off(self):
		frappe.db.set_single_value("Theme Manager Settings", "allow_user_customization", 0)
		frappe.clear_document_cache("Theme Manager Settings", "Theme Manager Settings")
		frappe.set_user(PLAIN)
		self.assertRaises(frappe.PermissionError, ThemeService().apply, "modern_dark", "User")

	def test_creation_and_editing_can_be_switched_off(self):
		frappe.db.set_single_value("Theme Manager Settings", "allow_theme_creation", 0)
		frappe.clear_document_cache("Theme Manager Settings", "Theme Manager Settings")
		frappe.set_user(ADMIN)
		self.assertRaises(frappe.PermissionError, make_theme, "tm_blocked")

	def test_only_active_themes_can_be_applied(self):
		make_theme("tm_inactive_one", status="Inactive")
		frappe.set_user(PLAIN)
		self.assertRaises(frappe.ValidationError, ThemeService().apply, "tm_inactive_one", "User")

	def test_library_hides_other_peoples_drafts(self):
		make_theme("tm_hidden_draft", status="Draft")
		frappe.set_user(PLAIN)
		from theme_manager.api import get_themes

		names = {theme["name"] for theme in get_themes()}
		self.assertNotIn("tm_hidden_draft", names)
		self.assertIn("modern_light", names)
