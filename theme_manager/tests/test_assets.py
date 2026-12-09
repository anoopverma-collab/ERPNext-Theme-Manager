"""Custom font validation. File lookups are mocked so no file is written to disk."""

from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase

from theme_manager.assets import MAX_FONT_BYTES, validate_font_file
from theme_manager.tests.helpers import make_theme

ALLOWED = frappe._dict(allow_upload=1, allow_custom_fonts=1)
URL = "/files/brand.woff2"


def file_record(is_private=0, file_size=1000):
	return patch("frappe.db.get_value", return_value=frappe._dict(is_private=is_private, file_size=file_size))


class TestCustomFont(IntegrationTestCase):
	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def test_blocked_until_the_administrator_allows_it(self):
		for settings in (
			frappe._dict(allow_upload=0, allow_custom_fonts=1),
			frappe._dict(allow_upload=1, allow_custom_fonts=0),
		):
			self.assertRaises(frappe.ValidationError, validate_font_file, URL, settings)

	def test_a_public_font_passes(self):
		with file_record():
			validate_font_file(URL, ALLOWED)

	def test_a_private_font_is_refused(self):
		with file_record(is_private=1):
			self.assertRaises(frappe.ValidationError, validate_font_file, URL, ALLOWED)

	def test_a_huge_font_is_refused(self):
		with file_record(file_size=MAX_FONT_BYTES + 1):
			self.assertRaises(frappe.ValidationError, validate_font_file, URL, ALLOWED)

	def test_a_missing_file_is_refused(self):
		with patch("frappe.db.get_value", return_value=None):
			self.assertRaises(frappe.ValidationError, validate_font_file, URL, ALLOWED)

	def test_wrong_type_or_odd_name_is_refused(self):
		for bad in ("/files/brand.exe", "/private/files/brand.woff2", "/files/my font.woff2"):
			self.assertRaises(frappe.ValidationError, validate_font_file, bad, ALLOWED)

	def test_a_theme_cannot_save_a_font_while_fonts_are_off(self):
		self.assertRaises(frappe.ValidationError, make_theme, "tm_font", font_family="Custom Font", custom_font=URL)
