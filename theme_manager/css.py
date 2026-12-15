"""Turns a Theme into CSS.

Every value is validated (hex, int, or a fixed choice) before it reaches the
output, so no free text is written into a stylesheet except `custom_css`,
which is checked separately.
"""

from theme_manager.assets import CUSTOM_FONT_STACK, font_face_rule, usable_font_url
from theme_manager.colour_math import contrast_ink, ink_scope, is_dark, mix
from theme_manager.components import ComponentCss
from theme_manager.effects import effect_rules
from theme_manager.icons import IconCss
from theme_manager.loaders import loader_rules
from theme_manager.status import dark_status_rules, light_status_rules
from theme_manager.validators import HEX_RE  # noqa: F401  (re-exported for the Theme controller)

# Frappe's v16 desk variables that each colour field drives.
COLOUR_VARS = {
	"primary_colour": ["--primary", "--primary-color"],
	"secondary_colour": ["--btn-default-bg"],
	"background_colour": ["--bg-color"],
	"content_background": ["--fg-color", "--card-bg", "--modal-bg"],
	"form_background": ["--tm-form-bg"],
	"header_colour": ["--navbar-bg"],
	"sidebar_colour": ["--surface-sidebar", "--desk-sidebar-bg"],
	"text_colour": ["--text-color", "--heading-color"],
	"secondary_text": ["--text-muted", "--text-light"],
	"button_colour": ["--btn-primary"],
	"link_colour": ["--tm-link"],
	"border_colour": ["--border-color"],
	"success_colour": ["--green-500"],
	"warning_colour": ["--orange-500"],
	"error_colour": ["--red-500"],
	"highlight_colour": ["--highlight-color"],
	# Icon colors are checked for contrast in icons.py, so they set no variable here.
	"icon_colour": [],
	"active_icon_colour": [],
}

COLOUR_FIELDS = tuple(COLOUR_VARS)

NUMBER_FIELDS = (
	"font_size",
	"heading_font_size",
	"body_font_size",
	"label_font_size",
	"line_height",
	"sidebar_width",
	"header_height",
	"content_spacing",
	"border_radius",
)

CHOICE_FIELDS = ("font_family", "font_weight", "button_shape", "sidebar_visibility", "animation_style", "loader_style", "icon_size", "icon_weight")

# The fields that make up a theme's look. Used to copy a base theme.
CONFIG_FIELDS = COLOUR_FIELDS + NUMBER_FIELDS + CHOICE_FIELDS

FONT_STACKS = {
	"System Default": None,
	"Inter": '"InterVariable", "Inter", sans-serif',
	"Arial": "Arial, Helvetica, sans-serif",
	"Helvetica": "Helvetica, Arial, sans-serif",
	"Verdana": "Verdana, Geneva, sans-serif",
	"Tahoma": "Tahoma, Geneva, sans-serif",
	"Trebuchet MS": '"Trebuchet MS", sans-serif',
	"Georgia": "Georgia, serif",
	"Times New Roman": '"Times New Roman", Times, serif',
}

FONT_WEIGHTS = {"Normal": 400, "Medium": 500, "Semibold": 600, "Bold": 700}
BUTTON_RADIUS = {"Square": "0px", "Rounded": "6px", "Pill": "9999px"}

# Frappe v16 paints most of the desk with these scale tokens, not --bg-color.
# Each step is the percentage of text colour mixed into the content background.
SURFACE_STEPS = {1: 4, 2: 8, 3: 14}
INK_STEPS = {7: 82, 4: 40, 3: 30, 2: 20, 1: 12}

# Frappe 16 paints Create and Save as solid espresso buttons from --bt-solid-* variables. Setting the
# variables, not background, keeps Frappe's own hover, active and disabled states working.
# Destructive (red) buttons keep their own colors.
_PRIMARY = "var(--btn-primary, var(--primary))"
SOLID_BUTTON_RULE = (
	'.es-button[data-variant="solid"]:not([data-theme="red"]):not(.btn-danger) { '
	f"--bt-solid-bg: {_PRIMARY}; "
	f"--bt-solid-bg-hover: color-mix(in srgb, {_PRIMARY} 86%, #000); "
	f"--bt-solid-bg-active: color-mix(in srgb, {_PRIMARY} 72%, #000); "
	"--bt-solid-fg: var(--tm-on-primary); }"
)

# Words that must never appear in custom CSS.
BLOCKED_CSS = ("@import", "javascript:", "expression(", "behavior:", "-moz-binding", "<", ">")


class ThemeCss:
	"""Builds CSS variables and global rules from a theme (a dict or a Document)."""

	def __init__(
		self, theme, allow_custom_css: bool = False, allow_custom_fonts: bool = False, allow_animations: bool = False
	):
		self.theme = theme
		self.allow_custom_css = allow_custom_css
		self.allow_custom_fonts = allow_custom_fonts
		self.allow_animations = allow_animations

	def build(self) -> str:
		"""The full stylesheet for the live desk. Empty when the theme sets nothing."""
		variables = self.variables()
		rules = self.rules(variables)
		if not variables and not rules:
			return ""
		root = ":root, [data-theme='light'], [data-theme='dark']"
		return f"{root} {{ {_declarations(variables)} }}\n" + "\n".join(rules)

	def variables(self) -> dict:
		"""Only the CSS variables. The designer preview uses these on its own."""
		out = {}
		out.update(self._colour_variables())
		out.update(self._scale_variables())
		out.update(self._contrast_variables())
		out.update(self._typography_variables())
		out.update(self._layout_variables())
		out.update(IconCss(self.theme).variables())
		return out

	def rules(self, variables: dict | None = None) -> list:
		"""Global rules that variables alone cannot express."""
		variables = self.variables() if variables is None else variables
		rules = []
		self._add_text_rules(variables, rules)
		self._add_contrast_rules(variables, rules)
		self._add_layout_rules(rules)
		if "--tm-form-bg" in variables:
			# Core paints the form body with --card-bg. Override only the body.
			# The tabs bar, cards and dialogs keep the content colour, so the tabs stand out.
			rules.append(".std-form-layout > .form-layout > .form-page { background-color: var(--tm-form-bg); }")
		if self._font_url():
			rules.insert(0, font_face_rule(self._font_url()))
		rules.extend(ComponentCss(self._value("components")).rules())
		if self.scheme() == "dark":
			rules.extend(dark_status_rules())
		elif self.scheme() == "light":
			rules.extend(light_status_rules())
		rules.extend(effect_rules(self.animation()))
		rules.extend(loader_rules(self._value("loader_style"), self.allow_animations))
		rules.extend(IconCss(self.theme, self.animation()).rules(variables))
		if self._value("link_colour"):
			rules.append(".layout-main-section a:not(.btn) { color: var(--tm-link); }")
		if self.allow_custom_css and self._value("custom_css"):
			rules.append(self._value("custom_css"))
		return rules

	def _colour_variables(self) -> dict:
		out = {}
		for field, names in COLOUR_VARS.items():
			value = self._value(field)
			if value and HEX_RE.match(value):
				out.update({name: value for name in names})
		return out

	def scheme(self) -> str | None:
		"""'dark' or 'light', judged from the content background. None when the theme sets no palette.

		The desk pins its own light/dark base to this, so Frappe's dark tokens never
		show through a light theme (or the other way round).
		"""
		if not (self._hex("text_colour") and self._hex("content_background")):
			return None
		return "dark" if is_dark(self._hex("content_background")) else "light"

	def _scale_variables(self) -> dict:
		"""Rebuild the desk's surface, ink and outline ramps from the theme's own colours.

		Without this a dark theme keeps the light ramp: dark text on a white surface.
		"""
		text, content = self._hex("text_colour"), self._hex("content_background")
		if not (text and content):
			return {}
		muted, border = self._hex("secondary_text"), self._hex("border_colour")
		# --surface-base paints the page body, including island pages such as workspaces.
		# Cards sit on the content colour instead, so the page is tinted and cards stay clean.
		out = {"--surface-base": self._hex("background_colour") or content, "color-scheme": self.scheme()}
		out.update({f"--surface-elevation-{n}": content for n in (1, 2, 3)})
		out["--popover-bg"] = content
		for step, pct in SURFACE_STEPS.items():
			out[f"--surface-gray-{step}"] = mix(text, pct, content)
		for step, pct in INK_STEPS.items():
			out[f"--ink-gray-{step}"] = mix(text, pct, content)
		out["--ink-gray-9"] = out["--ink-gray-8"] = text
		out["--ink-gray-6"] = muted or mix(text, 65, content)
		out["--ink-gray-5"] = mix(muted, 85, content) if muted else mix(text, 50, content)
		outline = border or mix(text, 12, content)
		out["--outline-gray-1"] = outline
		out["--outline-gray-2"] = mix(text, 15, outline)
		out["--outline-gray-3"] = mix(text, 30, outline)
		return out

	def _contrast_variables(self) -> dict:
		"""Readable text colours for surfaces that may be dark: header, sidebar, primary button."""
		sources = {
			"--tm-on-header": self._hex("header_colour"),
			"--tm-on-sidebar": self._hex("sidebar_colour"),
			"--tm-on-primary": self._hex("button_colour") or self._hex("primary_colour"),
		}
		return {name: contrast_ink(colour) for name, colour in sources.items() if colour}

	def _typography_variables(self) -> dict:
		out = {}
		stack = self._font_stack()
		if stack:
			out["--font-stack"] = stack
		body = self._number("body_font_size") or self._number("font_size")
		if body:
			out["--text-base"] = f"{body}px"
		# Theme-only variables. The rules below and the designer preview both read them.
		sizes = {
			"--tm-font-size": "font_size",
			"--tm-heading-size": "heading_font_size",
			"--tm-label-size": "label_font_size",
		}
		for name, field in sizes.items():
			if self._number(field):
				out[name] = f"{self._number(field)}px"
		if FONT_WEIGHTS.get(self._value("font_weight")):
			out["--tm-font-weight"] = str(FONT_WEIGHTS[self._value("font_weight")])
		if self._number("line_height"):
			out["--tm-line-height"] = str(self._number("line_height"))
		return out

	def _layout_variables(self) -> dict:
		out = {}
		radius = self._number("border_radius")
		# A blank number is stored as 0, so 0 means "keep the standard value".
		# Use the Square button shape for sharp button corners.
		if radius:
			out["--radius"] = f"{radius}px"
			out["--radius-md"] = f"{radius + 2}px"
			out["--radius-lg"] = f"{radius + 4}px"
		if self._number("sidebar_width"):
			out["--sidebar-width"] = f"{self._number('sidebar_width')}px"
		if self._number("header_height"):
			out["--navbar-height"] = f"{self._number('header_height')}px"
		if self._number("content_spacing"):
			out["--tm-spacing"] = f"{self._number('content_spacing')}px"
		shape = BUTTON_RADIUS.get(self._value("button_shape"))
		if shape:
			out["--tm-btn-radius"] = shape
		if self._sidebar_hidden():
			out["--tm-sidebar-display"] = "none"
		return out

	def _add_text_rules(self, variables: dict, rules: list):
		body = []
		if "--font-stack" in variables:
			body.append("font-family: var(--font-stack)")
		if "--tm-font-weight" in variables:
			body.append("font-weight: var(--tm-font-weight)")
		if "--tm-line-height" in variables:
			body.append("line-height: var(--tm-line-height)")
		if "--tm-font-size" in variables:
			body.append("font-size: var(--tm-font-size)")
		if body:
			rules.append(f"body {{ {'; '.join(body)}; }}")
		if "--tm-heading-size" in variables:
			rules.append("h1, h2, h3, h4, .title-text { font-size: var(--tm-heading-size); }")
		if "--tm-label-size" in variables:
			rules.append(".control-label, .form-group label { font-size: var(--tm-label-size); }")

	def _add_contrast_rules(self, variables: dict, rules: list):
		"""Re-scope the ink tokens inside the header and sidebar so their text stays readable."""
		for var, selector in (("--tm-on-header", ".navbar"), ("--tm-on-sidebar", ".body-sidebar")):
			if var in variables:
				rules.append(f"{selector} {{ {ink_scope(var)} }}")
		if "--tm-on-primary" in variables:
			rules.append(
				".btn.btn-primary { color: var(--tm-on-primary); background-color: var(--btn-primary, var(--primary)); }"
			)
			rules.append(SOLID_BUTTON_RULE)
		if variables.get("--tm-on-sidebar") == "#FFFFFF" and self.scheme() == "light":
			# Core paints the selected row with the content color (white here). White text on it vanishes.
			rules.append(".body-sidebar .active-sidebar { background: color-mix(in srgb, var(--tm-on-sidebar) 16%, transparent); }")
		if "--surface-elevation-1" in variables:
			# Core paints the whole workspace body with --fg-color (the white content colour).
			# Show the page tint there, and keep the widget boxes as white cards on top of it.
			rules.append('[data-page-route="Workspaces"] .layout-main-section { background-color: var(--bg-color); }')
			rules.append('[data-page-route="Workspaces"] .widget { background-color: var(--fg-color); }')

	def _add_layout_rules(self, rules: list):
		if self._number("header_height"):
			rules.append(".navbar { height: var(--navbar-height); }")
		if self._number("content_spacing"):
			rules.append(".layout-main-section { padding: var(--tm-spacing); }")
		if BUTTON_RADIUS.get(self._value("button_shape")):
			rules.append(".btn { border-radius: var(--tm-btn-radius); }")
		if self._sidebar_hidden():
			rules.append(".body-sidebar-container { display: var(--tm-sidebar-display) !important; }")

	def _sidebar_hidden(self) -> bool:
		# A missing value means "show": only an explicit 0 hides the sidebar.
		return self._value("sidebar_visibility") in (0, "0", False)

	def _value(self, field):
		# Works for both a dict and a frappe Document.
		return self.theme.get(field)

	def animation(self) -> str | None:
		"""The animation style, only when animations are allowed and the name is a known style."""
		style = self._value("animation_style")
		return style if self.allow_animations and effect_rules(style) else None

	def _font_stack(self) -> str | None:
		family = self._value("font_family")
		if family == "Custom Font":
			return CUSTOM_FONT_STACK if self._font_url() else None
		return FONT_STACKS.get(family)

	def _font_url(self) -> str | None:
		"""The attached font, only when custom fonts are allowed and the URL is safe."""
		if self.allow_custom_fonts and self._value("font_family") == "Custom Font":
			return usable_font_url(self._value("custom_font"))
		return None

	def _hex(self, field) -> str | None:
		"""A validated HEX colour, or None."""
		value = self._value(field)
		return value if value and HEX_RE.match(value) else None

	def _number(self, field):
		value = self._value(field)
		if value in (None, ""):
			return None
		try:
			number = float(value)
		except (TypeError, ValueError):
			return None
		return int(number) if number == int(number) else number


def find_blocked_css(css: str) -> str | None:
	"""Return the first blocked token found in `css`, or None when it is clean."""
	lowered = (css or "").lower()
	return next((token for token in BLOCKED_CSS if token in lowered), None)


def _declarations(variables: dict) -> str:
	return " ".join(f"{name}: {value};" for name, value in variables.items())
