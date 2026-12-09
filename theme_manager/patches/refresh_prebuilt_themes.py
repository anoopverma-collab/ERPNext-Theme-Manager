import frappe

from theme_manager.presets import PRESETS


def execute():
	"""Bring already-installed pre-built themes up to date with presets.py."""
	for preset in PRESETS:
		if not frappe.db.exists("Theme", preset["theme_code"]):
			continue
		theme = frappe.get_doc("Theme", preset["theme_code"])
		theme.update(preset["config"])
		theme.flags.ignore_permissions = True  # pre-built themes are locked for users
		theme.save()
