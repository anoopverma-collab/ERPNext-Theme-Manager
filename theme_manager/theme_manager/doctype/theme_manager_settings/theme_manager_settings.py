import frappe
from frappe import _
from frappe.model.document import Document

from theme_manager.api import drop_boot_cache


class ThemeManagerSettings(Document):
	def validate(self):
		if self.default_theme and frappe.db.get_value("Theme", self.default_theme, "status") != "Active":
			frappe.throw(_("The default theme must be Active."))

	def on_update(self):
		self.sync_default_flag()
		drop_boot_cache()

	def sync_default_flag(self):
		"""Keep Theme.is_default in line with the chosen default."""
		frappe.db.set_value("Theme", {"is_default": 1}, "is_default", 0, update_modified=False)
		if self.default_theme:
			frappe.db.set_value("Theme", self.default_theme, "is_default", 1, update_modified=False)
