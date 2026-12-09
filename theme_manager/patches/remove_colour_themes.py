import frappe

# Removed theme -> the closest theme that stays.
REMOVED = {
	"periwinkle": "modern_light",
	"dusty_violet": "modern_light",
	"steel_blue": "modern_dark",
	"deep_teal": "modern_dark",
}


def execute():
	"""Retire Auriga IT 012 to 015. Anyone who used one moves to the closest theme."""
	frappe.cache.delete_key("bootinfo")
	for code, fallback in REMOVED.items():
		if not frappe.db.exists("Theme", code):
			continue
		_move_users(code, fallback)
		# Pre-built themes refuse deletion. This patch is the one trusted way to retire one.
		frappe.db.set_value("Theme", code, {"is_system": 0, "is_default": 0})
		frappe.delete_doc("Theme", code, ignore_permissions=True, force=True)


def _move_users(code: str, fallback: str):
	"""Point every choice that names the removed theme at the fallback."""
	frappe.db.set_value("User Theme Preference", {"selected_theme": code}, "selected_theme", fallback)
	frappe.db.set_value("Theme Assignment", {"theme": code}, "theme", fallback)
	if frappe.db.get_single_value("Theme Manager Settings", "default_theme") == code:
		frappe.db.set_single_value("Theme Manager Settings", "default_theme", fallback)
