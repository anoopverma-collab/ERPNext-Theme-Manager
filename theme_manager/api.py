import frappe
from frappe import _

from theme_manager.css import CONFIG_FIELDS, ThemeCss

LIBRARY_FIELDS = [
	"name",
	"theme_name",
	"description",
	"theme_type",
	"status",
	"is_system",
	"preview_image",
	"owner",
	*CONFIG_FIELDS,
]
MAX_PREVIEW_PAYLOAD = 20_000
CLASSIC_THEME = "erpnext_classic"
CHANGED_EVENT = "theme_manager_changed"


def boot_session(bootinfo):
	"""Hook: give the desk loader the CSS for the signed-in user."""
	if frappe.session.user == "Guest":
		return
	bootinfo.theme_manager = ThemeService().payload()


@frappe.whitelist(methods=["GET"])
def get_active_theme():
	return ThemeService().payload()


@frappe.whitelist(methods=["GET"])
def get_themes():
	"""Themes the user may see in the library. Without write access, others' drafts stay hidden."""
	service = ThemeService()
	or_filters = None
	if not service.can_edit_all():
		or_filters = [["status", "=", "Active"], ["owner", "=", frappe.session.user]]
	themes = frappe.get_list(
		"Theme", fields=LIBRARY_FIELDS, or_filters=or_filters, order_by="theme_name"
	)
	# Classic is the standard look, so it always leads. sort() is stable, so the rest keep name order.
	themes.sort(key=lambda theme: theme["name"] != CLASSIC_THEME)
	active = service.resolve_theme_name()
	for theme in themes:
		theme["is_applied"] = int(theme["name"] == active)
	return themes


@frappe.whitelist(methods=["POST"])
def apply_theme(theme: str, scope: str = "User"):
	return ThemeService().apply(theme, scope)


@frappe.whitelist(methods=["POST"])
def reset_theme(scope: str = "User"):
	return ThemeService().reset(scope)


@frappe.whitelist(methods=["POST"])
def preview_variables(values: str):
	"""CSS variables for unsaved form values. Never touches the live desk."""
	frappe.has_permission("Theme", "read", throw=True)
	if len(values) > MAX_PREVIEW_PAYLOAD:
		frappe.throw(_("Preview data is too large."))
	return ThemeCss(frappe.parse_json(values)).variables()


class ThemeService:
	"""Picks which theme a user sees and applies or resets it."""

	def __init__(self):
		self.user = frappe.session.user
		self.settings = frappe.get_cached_doc("Theme Manager Settings")

	def payload(self) -> dict:
		name, source = self.resolve()
		builder = self.builder_for(name)
		return {
			"enabled": bool(self.settings.enable_theme_manager),
			"theme": name,
			"source": source,
			"css": builder.build() if builder else "",
			"scheme": builder.scheme() if builder else None,
			"animation": builder.animation() if builder else None,
			"can_customize": self.can_customize(),
			"can_manage": self.can_manage(),
		}

	def resolve_theme_name(self) -> str | None:
		return self.resolve()[0]

	def resolve(self) -> tuple:
		"""The theme this user sees and why: (name, source). Name None means standard ERPNext.

		Order, first Active theme wins:
		personal preference, user assignment, company assignment, organization default.
		"""
		if not self.settings.enable_theme_manager:
			return None, None
		for source, finder in self._candidates():
			name = finder()
			if self._is_active(name):
				return name, source
		return None, None

	def builder_for(self, theme_name: str | None) -> ThemeCss | None:
		if not theme_name:
			return None
		theme = frappe.get_cached_doc("Theme", theme_name)
		return ThemeCss(
			theme,
			allow_custom_css=bool(self.settings.allow_custom_css),
			allow_custom_fonts=bool(self.settings.allow_upload and self.settings.allow_custom_fonts),
			allow_animations=bool(self.settings.allow_animations),
		)

	def _candidates(self) -> list:
		candidates = []
		if self.settings.allow_user_customization:
			candidates.append(("User preference", self._preferred_theme))
		candidates += [
			("User assignment", lambda: self._assigned_theme("User", "user", self.user)),
			("Company assignment", lambda: self._assigned_theme("Company", "company", self._company())),
			("Organization default", lambda: self.settings.default_theme),
		]
		return candidates

	def _preferred_theme(self) -> str | None:
		return frappe.db.get_value("User Theme Preference", self.user, "selected_theme")

	def _assigned_theme(self, level: str, field: str, value: str | None) -> str | None:
		if not value:
			return None
		filters = {"assignment_level": level, field: value, "effective_status": "Active"}
		return frappe.db.get_value("Theme Assignment", filters, "theme")

	def _company(self) -> str | None:
		return frappe.defaults.get_user_default("Company") or frappe.defaults.get_global_default("company")

	def css_for(self, theme_name: str | None) -> str:
		builder = self.builder_for(theme_name)
		return builder.build() if builder else ""

	def apply(self, theme: str, scope: str) -> dict:
		self._require_enabled()
		self._require_scope(scope)
		if not self._is_active(theme):
			frappe.throw(_("Theme {0} is not available.").format(frappe.bold(theme)))
		if scope == "Organization":
			self._set_default_theme(theme)
		else:
			self._set_user_theme(theme)
		return self.payload()

	def reset(self, scope: str) -> dict:
		self._require_scope(scope)
		if scope == "Organization":
			self._set_default_theme(None)
		else:
			frappe.delete_doc("User Theme Preference", self.user, ignore_permissions=True, force=True)
			self._drop_boot_cache(self.user)
		return self.payload()

	def can_manage(self) -> bool:
		"""Whoever may create themes may also set the organization theme. Standard Frappe permission."""
		return bool(frappe.has_permission("Theme", "create", user=self.user))

	def can_edit_all(self) -> bool:
		"""Write access that is not limited to own themes. Such users also see other people's drafts."""
		return bool(frappe.has_permission("Theme", "write", user=self.user))

	def can_customize(self) -> bool:
		return bool(self.settings.enable_theme_manager and self.settings.allow_user_customization)

	def _require_enabled(self):
		if not self.settings.enable_theme_manager:
			frappe.throw(_("Theme Manager is disabled."))

	def _require_scope(self, scope: str):
		if scope not in ("User", "Organization"):
			frappe.throw(_("Scope must be User or Organization."))
		if scope == "Organization" and not self.can_manage():
			frappe.throw(_("You do not have permission to change the organization theme."), frappe.PermissionError)
		if scope == "User" and not self.can_customize():
			frappe.throw(_("Personal themes are not allowed."), frappe.PermissionError)

	def _set_default_theme(self, theme: str | None):
		settings = frappe.get_doc("Theme Manager Settings")
		settings.default_theme = theme
		settings.save(ignore_permissions=True)  # also clears every user's boot cache

	def _set_user_theme(self, theme: str):
		if frappe.db.exists("User Theme Preference", self.user):
			pref = frappe.get_doc("User Theme Preference", self.user)
			pref.selected_theme = theme
			pref.save(ignore_permissions=True)
		else:
			frappe.get_doc(
				{"doctype": "User Theme Preference", "user": self.user, "selected_theme": theme}
			).insert(ignore_permissions=True)
		self._drop_boot_cache(self.user)

	def _is_active(self, theme: str | None) -> bool:
		return bool(theme) and frappe.db.get_value("Theme", theme, "status") == "Active"

	def _drop_boot_cache(self, user: str):
		drop_boot_cache(user)


def drop_boot_cache(user: str | None = None):
	"""The desk boot payload is cached per user. Drop it so a new theme shows on reload.

	No user means everyone, e.g. when the organization default or a theme changes.
	Open desk tabs hear the realtime event and fetch their theme again, so nobody reloads.
	"""
	if user:
		frappe.cache.hdel("bootinfo", user)
	else:
		frappe.cache.delete_key("bootinfo")
	frappe.publish_realtime(CHANGED_EVENT, user=user, after_commit=True)
