import frappe

from theme_manager.presets import PRESETS


def execute():
	"""Give each pre-built theme its Auriga IT name. The theme code, which is the record name, stays."""
	for preset in PRESETS:
		code, name = preset["theme_code"], preset["theme_name"]
		if frappe.db.get_value("Theme", code, "theme_name") not in (None, name):
			frappe.db.set_value("Theme", code, "theme_name", name)  # locked system theme: trusted patch only
	frappe.cache.delete_key("bootinfo")
