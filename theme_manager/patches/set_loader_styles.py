import frappe

from theme_manager.presets import PRESETS


def execute():
	"""Give each pre-built theme its loader style. A theme that already has one is left alone.

	Pre-built themes are locked, so only this trusted patch writes them.
	"""
	for preset in PRESETS:
		style = preset["config"].get("loader_style")
		if style and frappe.db.exists("Theme", preset["theme_code"]) and not frappe.db.get_value("Theme", preset["theme_code"], "loader_style"):
			frappe.db.set_value("Theme", preset["theme_code"], "loader_style", style)
	frappe.cache.delete_key("bootinfo")
