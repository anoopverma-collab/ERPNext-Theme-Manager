import frappe


def make_user(email: str, roles: list):
	"""Create a throwaway user with exactly these roles. Callers roll the transaction back."""
	if frappe.db.exists("User", email):
		frappe.delete_doc("User", email, force=True, ignore_permissions=True)
	return frappe.get_doc(
		{
			"doctype": "User",
			"email": email,
			"first_name": email.split("@")[0],
			"send_welcome_email": 0,
			"roles": [{"role": role} for role in roles],
		}
	).insert(ignore_permissions=True)


def make_theme(code: str, **values):
	"""Insert an Active theme as the current user."""
	return frappe.get_doc(
		{"doctype": "Theme", "theme_name": code, "theme_code": code, "status": "Active", **values}
	).insert()


def clean_state():
	"""The site may already hold a default or a preference. Hide them inside this transaction.

	Call this from setUp only. It writes, and only the rollback in tearDown undoes it.
	"""
	frappe.db.set_single_value("Theme Manager Settings", "default_theme", None)
	frappe.db.delete("User Theme Preference")
	frappe.db.delete("Theme Assignment")
	clear_caches()


def clear_caches():
	"""Rollback does not touch Redis. Call this from tearDown, after the rollback. It never writes."""
	from theme_manager.api import drop_boot_cache

	frappe.clear_document_cache("Theme Manager Settings", "Theme Manager Settings")
	drop_boot_cache()
