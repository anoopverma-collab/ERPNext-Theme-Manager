import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime

from theme_manager.api import drop_boot_cache


class UserThemePreference(Document):
	def validate(self):
		if frappe.db.get_value("Theme", self.selected_theme, "status") != "Active":
			frappe.throw(_("Theme {0} is not available.").format(frappe.bold(self.selected_theme)))
		self.last_applied_on = now_datetime()

	def on_update(self):
		drop_boot_cache(self.user)

	def on_trash(self):
		drop_boot_cache(self.user)
