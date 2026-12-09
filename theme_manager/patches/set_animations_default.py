import frappe

SETTINGS = "Theme Manager Settings"


def execute():
	"""Give Allow Animations its default on sites that installed before the field existed.

	A new field's default only reaches new records, not an existing Single, and
	get_single_value returns 0 for a field that was never stored. So ask whether a row
	exists. If an administrator ever saved a value, even 0, leave it alone.
	"""
	if _is_stored("allow_animations"):
		return
	settings = frappe.get_doc(SETTINGS)
	settings.allow_animations = 1
	settings.save(ignore_permissions=True)  # patch runs as a system task


def _is_stored(fieldname: str) -> bool:
	singles = frappe.qb.DocType("Singles")
	rows = (
		frappe.qb.from_(singles)
		.select(singles.value)
		.where((singles.doctype == SETTINGS) & (singles.field == fieldname))
		.run()
	)
	return bool(rows)
