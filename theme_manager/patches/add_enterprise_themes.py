import frappe

from theme_manager.install import seed_themes

REMOVED = "high_contrast"


def execute():
	"""Add the new pre-built themes and remove High Contrast if nobody uses it."""
	seed_themes()
	if frappe.db.exists("Theme", REMOVED) and not _in_use(REMOVED):
		# Pre-built themes refuse deletion. This patch is the one trusted way to retire one.
		frappe.db.set_value("Theme", REMOVED, {"is_system": 0, "is_default": 0})
		frappe.delete_doc("Theme", REMOVED, ignore_permissions=True, force=True)
		frappe.cache.delete_key("bootinfo")


def _in_use(code: str) -> bool:
	"""A theme in use is kept, so no user loses a theme they chose."""
	if frappe.db.exists("User Theme Preference", {"selected_theme": code}):
		return True
	if frappe.db.exists("Theme Assignment", {"theme": code}):
		return True
	return frappe.db.get_single_value("Theme Manager Settings", "default_theme") == code
