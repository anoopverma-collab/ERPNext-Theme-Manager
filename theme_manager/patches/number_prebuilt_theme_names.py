import frappe

from theme_manager.presets import PRESETS


def execute():
	"""Name pre-built themes Auriga IT 001, 002 and so on. The description keeps the style name.

	The theme code, which is the record name, stays. Pre-built themes are locked, so only this
	trusted patch writes them.
	"""
	for preset in PRESETS:
		code = preset["theme_code"]
		if frappe.db.exists("Theme", code):
			frappe.db.set_value("Theme", code, {"theme_name": preset["theme_name"], "description": preset["description"]})
	frappe.cache.delete_key("bootinfo")
