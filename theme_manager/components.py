"""Component-level styling (FRD Phase 5).

Each component maps to selectors that exist in the Frappe v16 desk CSS.
Only the colours and radius a designer sets are written, and every colour is
checked as HEX first, so no free text reaches the stylesheet.
"""

from theme_manager.validators import is_hex

# base: the component itself. hover / active: optional state selectors.
COMPONENTS = {
	"Navbar": {"base": ".navbar"},
	"Sidebar": {"base": ".body-sidebar"},
	"Buttons": {
		"base": ".btn.btn-default",
		"hover": ".btn.btn-default:hover",
		"active": ".btn.btn-default:active",
	},
	"Primary Buttons": {
		"base": ".btn.btn-primary",
		"hover": ".btn.btn-primary:hover",
		"active": ".btn.btn-primary:active",
	},
	"Forms": {"base": ".form-layout"},
	"Inputs": {
		"base": ".form-control",
		"hover": ".form-control:hover",
		"active": ".form-control:focus",
	},
	"Tables": {
		"base": ".list-row, .grid-row",
		"hover": ".list-row:hover, .grid-row:hover",
	},
	"Cards": {"base": ".frappe-card, .widget"},
	"Dialogs": {"base": ".modal-content"},
	"Tabs": {
		"base": ".form-tabs-list .nav-link",
		"hover": ".form-tabs-list .nav-link:hover",
		"active": ".form-tabs-list .nav-link.active",
	},
	"Workspace": {"base": '[data-page-route="Workspaces"] .layout-main-section'},
	"Dashboard": {"base": ".number-widget-box", "hover": ".number-widget-box:hover"},
}

COLOUR_PROPERTIES = {
	"background_colour": "background-color",
	"text_colour": "color",
	"border_colour": "border-color",
}
MAX_RADIUS = 50


class ComponentCss:
	"""Builds CSS rules from the rows of a theme's components table."""

	def __init__(self, rows):
		self.rows = rows or []

	def rules(self) -> list:
		rules = []
		for row in self.rows:
			spec = COMPONENTS.get(row.get("component_name"))
			if not spec:
				continue
			self._add(rules, spec["base"], self._base_declarations(row))
			self._add(rules, spec.get("hover"), self._background(row, "hover_background"))
			self._add(rules, spec.get("active"), self._background(row, "active_background"))
		return rules

	def _base_declarations(self, row) -> list:
		out = [f"{prop}: {row.get(field)}" for field, prop in COLOUR_PROPERTIES.items() if is_hex(row.get(field))]
		radius = _radius(row.get("border_radius"))
		if radius:
			out.append(f"border-radius: {radius}px")
		return out

	def _background(self, row, field) -> list:
		return [f"background-color: {row.get(field)}"] if is_hex(row.get(field)) else []

	def _add(self, rules: list, selector, declarations: list):
		if selector and declarations:
			rules.append(f"{selector} {{ {'; '.join(declarations)}; }}")


def _radius(value):
	"""A whole number from 1 to MAX_RADIUS. 0 or blank means keep the standard value."""
	try:
		number = int(value or 0)
	except (TypeError, ValueError):
		return 0
	return number if 0 < number <= MAX_RADIUS else 0
