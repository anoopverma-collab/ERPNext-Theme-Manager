import frappe
from frappe import _
from frappe.model.document import Document

from theme_manager.api import MANAGER_ROLES, drop_boot_cache
from theme_manager.assets import validate_font_file
from theme_manager.components import COMPONENTS, MAX_RADIUS
from theme_manager.css import COLOUR_FIELDS, CONFIG_FIELDS, find_blocked_css
from theme_manager.validators import is_hex

# Fields that make up a theme's look. Pre-built themes may not change any of these.
LOCKED_ON_SYSTEM_THEME = (
	*CONFIG_FIELDS,
	"theme_name",
	"description",
	"custom_css",
	"custom_font",
	"theme_type",
)
COMPONENT_COLOURS = ("background_colour", "text_colour", "border_colour", "hover_background", "active_background")


class Theme(Document):
	def validate(self):
		self.set_theme_code()
		self.lock_system_flag()
		self.protect_system_theme()
		self.check_settings_allow_change()
		self.check_status_permission()
		self.check_colours()
		self.check_components()
		self.check_custom_css()
		self.check_custom_font()

	def on_update(self):
		drop_boot_cache()

	def on_trash(self):
		if self.is_system:
			frappe.throw(_("Pre-built themes cannot be deleted. Deactivate it instead."))
		if self.is_default:
			frappe.throw(_("This is the organization default. Choose another default first."))
		drop_boot_cache()

	@frappe.whitelist()
	def duplicate(self, theme_name: str):
		"""Copy this theme into a new Draft theme. The source is left unchanged."""
		frappe.has_permission("Theme", "read", doc=self, throw=True)
		frappe.has_permission("Theme", "create", throw=True)
		if not self._settings().allow_duplication:
			frappe.throw(_("Duplicating themes is not allowed."))

		copy = frappe.get_doc(
			{
				"doctype": "Theme",
				"theme_name": theme_name,
				"theme_code": frappe.scrub(theme_name),
				"description": self.description,
				"theme_type": self.theme_type,
				"base_theme": self.name,
				"status": "Draft",
				**{field: self.get(field) for field in CONFIG_FIELDS},
			}
		)
		copy.insert()
		return copy.name

	def set_theme_code(self):
		if self.is_new():
			self.theme_code = frappe.scrub(self.theme_code or self.theme_name)

	def lock_system_flag(self):
		"""Only the installer may mark a theme as pre-built."""
		if self._is_trusted_write():
			return
		if self.is_new():
			self.is_system = 0
		elif self.has_value_changed("is_system"):
			self.is_system = self.get_doc_before_save().is_system

	def protect_system_theme(self):
		if not self.is_system or self.is_new() or self._is_trusted_write():
			return
		changed = [field for field in LOCKED_ON_SYSTEM_THEME if self.has_value_changed(field)]
		before = self.get_doc_before_save()
		if before and _component_rows(before) != _component_rows(self):
			changed.append("components")
		if changed:
			frappe.throw(
				_("Pre-built themes cannot be edited. Duplicate it to make your own version."),
				title=_("Pre-built Theme"),
			)

	def check_settings_allow_change(self):
		if self._is_trusted_write() or self.is_system:
			return
		settings = self._settings()
		if self.is_new() and not settings.allow_theme_creation:
			frappe.throw(_("Creating themes is not allowed."), frappe.PermissionError)
		if not self.is_new() and not settings.allow_theme_editing:
			frappe.throw(_("Editing themes is not allowed."), frappe.PermissionError)

	def check_status_permission(self):
		"""Designers can save Drafts. Making a theme Active needs an administrator."""
		if self._is_trusted_write() or self.status != "Active":
			return
		if self.is_new() or self.has_value_changed("status"):
			if not MANAGER_ROLES & set(frappe.get_roles()):
				frappe.throw(_("Only a Theme Administrator can activate a theme."), frappe.PermissionError)

	def check_colours(self):
		for field in COLOUR_FIELDS:
			value = self.get(field)
			if value and not is_hex(value):
				label = self.meta.get_label(field)
				frappe.throw(_("{0} must be a HEX colour such as #2563EB.").format(label))

	def check_components(self):
		seen = set()
		for row in self.components:
			if row.component_name not in COMPONENTS:
				frappe.throw(_("Row {0}: unknown component {1}.").format(row.idx, frappe.bold(row.component_name)))
			if row.component_name in seen:
				frappe.throw(_("Row {0}: {1} is already styled in another row.").format(row.idx, row.component_name))
			seen.add(row.component_name)
			for field in COMPONENT_COLOURS:
				if row.get(field) and not is_hex(row.get(field)):
					frappe.throw(_("Row {0}: {1} must be a HEX colour.").format(row.idx, row.meta.get_label(field)))
			if not 0 <= (row.border_radius or 0) <= MAX_RADIUS:
				frappe.throw(_("Row {0}: radius must be between 0 and {1}.").format(row.idx, MAX_RADIUS))

	def check_custom_css(self):
		if not self.custom_css:
			return
		blocked = find_blocked_css(self.custom_css)
		if blocked:
			frappe.throw(_("Custom CSS cannot contain {0}.").format(frappe.bold(blocked)))
		if self._is_untrusted_change("custom_css") and not self._settings().allow_custom_css:
			frappe.throw(_("Custom CSS is not allowed. Turn on Allow Custom CSS in Theme Manager Settings."))

	def check_custom_font(self):
		if self.custom_font and self._is_untrusted_change("custom_font"):
			validate_font_file(self.custom_font, self._settings())

	def _is_untrusted_change(self, field: str) -> bool:
		return not self._is_trusted_write() and (self.is_new() or self.has_value_changed(field))

	def _settings(self):
		return frappe.get_cached_doc("Theme Manager Settings")

	def _is_trusted_write(self) -> bool:
		"""Installer and patches write with ignore_permissions."""
		return bool(self.flags.ignore_permissions or frappe.flags.in_install)


def _component_rows(theme) -> list:
	"""The component table as plain tuples, so two versions of a theme can be compared."""
	fields = ("component_name", *COMPONENT_COLOURS, "border_radius")
	return [tuple(row.get(field) for field in fields) for row in theme.components]
