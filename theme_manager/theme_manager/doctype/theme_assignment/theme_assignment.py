import frappe
from frappe import _
from frappe.model.document import Document

from theme_manager.api import drop_boot_cache


class ThemeAssignment(Document):
	def validate(self):
		self.clear_unused_target()
		self.check_theme_is_active()
		self.check_one_active_assignment_per_target()

	def on_update(self):
		drop_boot_cache()

	def on_trash(self):
		drop_boot_cache()

	def clear_unused_target(self):
		if self.assignment_level == "User":
			self.company = None
		else:
			self.user = None

	def check_theme_is_active(self):
		if self.effective_status == "Active" and frappe.db.get_value("Theme", self.theme, "status") != "Active":
			frappe.throw(_("Theme {0} is not Active.").format(frappe.bold(self.theme)))

	def check_one_active_assignment_per_target(self):
		if self.effective_status != "Active":
			return
		target = {"user": self.user} if self.assignment_level == "User" else {"company": self.company}
		clash = frappe.db.exists(
			"Theme Assignment",
			{
				"assignment_level": self.assignment_level,
				"effective_status": "Active",
				"name": ("!=", self.name),
				**target,
			},
		)
		if clash:
			frappe.throw(
				_("{0} already has an Active assignment ({1}). Set that one to Inactive first.").format(
					frappe.bold(self.user or self.company), clash
				)
			)
