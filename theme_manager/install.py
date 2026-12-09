import frappe
from frappe import _

from theme_manager.presets import PRESETS

ROLES = ("Theme Administrator", "Theme Designer")
MIN_FRAPPE_MAJOR = 16  # the palette maps to the v16 desk's design tokens


def before_install():
	"""Stop early on a Frappe version the CSS variables were not built for."""
	major = int(frappe.__version__.split(".")[0])
	if major < MIN_FRAPPE_MAJOR:
		frappe.throw(
			_("Theme Manager needs Frappe {0} or later. This site runs {1}.").format(
				MIN_FRAPPE_MAJOR, frappe.__version__
			)
		)


def after_install():
	create_roles()
	seed_themes()


def create_roles():
	for role in ROLES:
		if not frappe.db.exists("Role", role):
			frappe.get_doc({"doctype": "Role", "role_name": role, "desk_access": 1}).insert(
				ignore_permissions=True
			)


def seed_themes():
	"""Create the pre-built themes. Safe to run again: existing themes are left alone."""
	for preset in PRESETS:
		if frappe.db.exists("Theme", preset["theme_code"]):
			continue
		frappe.get_doc(
			{
				"doctype": "Theme",
				"theme_name": preset["theme_name"],
				"theme_code": preset["theme_code"],
				"description": preset["description"],
				"theme_type": preset["theme_type"],
				"status": "Active",
				"is_system": 1,
				**preset["config"],
			}
		).insert(ignore_permissions=True)
