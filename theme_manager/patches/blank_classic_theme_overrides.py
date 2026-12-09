import frappe

from theme_manager.css import CONFIG_FIELDS


def execute():
	"""ERPNext Classic must override nothing. Older installs filled its blanks with defaults."""
	if not frappe.db.exists("Theme", "erpnext_classic"):
		return
	theme = frappe.get_doc("Theme", "erpnext_classic")
	for field in CONFIG_FIELDS:
		theme.set(field, None)
	theme.sidebar_visibility = 1
	theme.flags.ignore_permissions = True  # pre-built themes are locked for users
	theme.save()
