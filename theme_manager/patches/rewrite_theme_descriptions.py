import frappe

from theme_manager.presets import PRESETS


def execute():
	"""Give the pre-built themes their plain descriptions. Your own themes are never touched."""
	for preset in PRESETS:
		code = preset["theme_code"]
		if frappe.db.get_value("Theme", code, "is_system"):
			# Pre-built themes are locked for users, so this trusted patch writes directly.
			frappe.db.set_value("Theme", code, "description", preset["description"])
	frappe.cache.delete_key("bootinfo")
