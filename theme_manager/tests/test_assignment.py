from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase

from theme_manager.api import ThemeService
from theme_manager.tests.helpers import clean_state, clear_caches


class TestThemeAssignment(IntegrationTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		clean_state()
		self.company = frappe.db.get_value("Company", {}, "name")

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()
		clear_caches()

	def assign(self, theme, level="User", target="Administrator", status="Active"):
		field = "user" if level == "User" else "company"
		return frappe.get_doc(
			{
				"doctype": "Theme Assignment",
				"theme": theme,
				"assignment_level": level,
				field: target,
				"effective_status": status,
			}
		).insert()

	def test_user_assignment_is_used(self):
		self.assign("modern_dark")
		self.assertEqual(ThemeService().resolve(), ("modern_dark", "User assignment"))

	def test_user_assignment_beats_the_organization_default(self):
		ThemeService().apply("modern_light", "Organization")
		self.assign("modern_dark")
		self.assertEqual(ThemeService().resolve(), ("modern_dark", "User assignment"))

	def test_personal_choice_beats_an_assignment(self):
		self.assign("modern_dark")
		ThemeService().apply("minimal_grey", "User")
		self.assertEqual(ThemeService().resolve(), ("minimal_grey", "User preference"))

	def test_assignment_wins_when_personal_themes_are_off(self):
		frappe.db.set_single_value("Theme Manager Settings", "allow_user_customization", 0)
		frappe.clear_document_cache("Theme Manager Settings", "Theme Manager Settings")
		self.assign("modern_dark")
		self.assertEqual(ThemeService().resolve(), ("modern_dark", "User assignment"))

	def test_company_assignment_is_used_when_there_is_no_user_assignment(self):
		if not self.company:
			self.skipTest("No Company on this site")
		self.assign("professional_blue", "Company", self.company)
		with patch("frappe.defaults.get_user_default", return_value=self.company):
			self.assertEqual(ThemeService().resolve(), ("professional_blue", "Company assignment"))

	def test_user_assignment_beats_company_assignment(self):
		if not self.company:
			self.skipTest("No Company on this site")
		self.assign("professional_blue", "Company", self.company)
		self.assign("modern_dark")
		with patch("frappe.defaults.get_user_default", return_value=self.company):
			self.assertEqual(ThemeService().resolve(), ("modern_dark", "User assignment"))

	def test_inactive_assignment_is_ignored(self):
		self.assign("modern_dark", status="Inactive")
		self.assertEqual(ThemeService().resolve(), (None, None))

	def test_organization_default_is_the_last_fallback(self):
		ThemeService().apply("modern_light", "Organization")
		self.assertEqual(ThemeService().resolve(), ("modern_light", "Organization default"))

	def test_only_one_active_assignment_per_user(self):
		self.assign("modern_dark")
		self.assertRaises(frappe.ValidationError, self.assign, "modern_light")

	def test_a_second_assignment_is_fine_when_the_first_is_inactive(self):
		self.assign("modern_dark", status="Inactive")
		self.assign("modern_light")

	def test_an_assignment_needs_an_active_theme(self):
		frappe.db.set_value("Theme", "minimal_grey", "status", "Inactive")
		self.assertRaises(frappe.ValidationError, self.assign, "minimal_grey")

	def test_disabling_the_manager_ignores_assignments(self):
		self.assign("modern_dark")
		frappe.db.set_single_value("Theme Manager Settings", "enable_theme_manager", 0)
		frappe.clear_document_cache("Theme Manager Settings", "Theme Manager Settings")
		self.assertEqual(ThemeService().payload()["css"], "")
