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
		make_user(PLAIN, ["Desk User"])

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()
		clear_caches()

	def test_a_new_theme_starts_active_for_whoever_may_create_it(self):
		"""No role decides the status. The DocType permission decides who may create."""
		frappe.set_user(DESIGNER)
		theme = frappe.get_doc({"doctype": "Theme", "theme_name": "tm_default", "theme_code": "tm_default"}).insert()
		self.assertEqual(theme.status, "Active")
		self.assertEqual(theme.owner, DESIGNER)

	def test_whoever_may_edit_themes_can_apply_for_me_or_for_everyone(self):
		frappe.set_user(DESIGNER)
		make_theme("tm_for_all")
		self.assertEqual(ThemeService().apply("tm_for_all", "User")["theme"], "tm_for_all")
		self.assertEqual(ThemeService().apply("tm_for_all", "Organization")["theme"], "tm_for_all")
		self.assertEqual(frappe.db.get_single_value("Theme Manager Settings", "default_theme"), "tm_for_all")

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

	def test_theme_administrator_can_create_but_not_delete(self):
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

	def test_nobody_applies_a_draft_not_even_its_owner(self):
		frappe.set_user(DESIGNER)
		make_theme("tm_own_draft", status="Draft")
		self.assertRaises(frappe.ValidationError, ThemeService().apply, "tm_own_draft", "User")

	def test_library_hides_other_peoples_drafts(self):
		make_theme("tm_hidden_draft", status="Draft")
		frappe.set_user(PLAIN)
		from theme_manager.api import get_themes

		names = {theme["name"] for theme in get_themes()}
		self.assertNotIn("tm_hidden_draft", names)
		self.assertIn("modern_light", names)

	def test_library_lists_erpnext_classic_first(self):
		from theme_manager.api import get_themes

		names = [theme["name"] for theme in get_themes()]
		self.assertEqual(names[0], "erpnext_classic")
		rest = [theme["theme_name"] for theme in get_themes()[1:]]
		self.assertEqual(rest, sorted(rest))


class TestLiveUpdate(IntegrationTestCase):
	def test_dropping_the_cache_tells_open_tabs(self):
		from unittest.mock import patch

		from theme_manager.api import CHANGED_EVENT, drop_boot_cache

		with patch("frappe.publish_realtime") as publish:
			drop_boot_cache("someone@example.com")
			drop_boot_cache()
		self.assertEqual(publish.call_args_list[0].args[0], CHANGED_EVENT)
		self.assertEqual(publish.call_args_list[0].kwargs["user"], "someone@example.com")
		self.assertIsNone(publish.call_args_list[1].kwargs["user"])  # no user: every open tab
		self.assertTrue(all(call.kwargs["after_commit"] for call in publish.call_args_list))


class TestApplyToEveryoneIsLive(IntegrationTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		clean_state()

	def tearDown(self):
		frappe.db.rollback()
		clear_caches()

	def test_the_organization_theme_reaches_every_open_tab(self):
		from unittest.mock import patch

		from theme_manager.api import CHANGED_EVENT

		with patch("frappe.publish_realtime") as publish:
			ThemeService().apply("modern_dark", "Organization")
		everyone = [c for c in publish.call_args_list if c.args and c.args[0] == CHANGED_EVENT and c.kwargs.get("user") is None]
		self.assertTrue(everyone, "no site-wide theme_manager_changed event was sent")
		self.assertTrue(all(c.kwargs["after_commit"] for c in everyone))
