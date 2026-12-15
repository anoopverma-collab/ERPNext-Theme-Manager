import frappe

from theme_manager.presets import PRESETS


def execute():
	"""Rename "Auriga IT 001" and so on to "AURI - 001". The theme code, which is the record name, stays.

	Pre-built themes are locked, so only this trusted patch writes them. Your own themes are not touched.
	"""
	for preset in PRESETS:
		code = preset["theme_code"]
		if frappe.db.exists("Theme", code):
			frappe.db.set_value("Theme", code, "theme_name", preset["theme_name"])
	frappe.cache.delete_key("bootinfo")
