"""Icon styling for a theme.

Frappe draws icons as SVGs that take their color from --icon-stroke. A theme can set
the color, size and stroke weight. A custom color is checked against the surface it
sits on and dropped when it would be hard to see. Every value is a validated hex or a
fixed choice.
"""

from theme_manager.colour_math import contrast_ratio
from theme_manager.effects import MOTION, accent
from theme_manager.validators import is_hex

MIN_CONTRAST = 3.0  # WCAG 1.4.11, non-text contrast
SIZE_SCALE = {"Small": "0.85", "Large": "1.2"}  # Default keeps the standard size
WEIGHT_STROKE = {"Thin": "1", "Bold": "2.25"}  # Normal keeps the standard weight
FRAPPE_SIZES = {"icon": 20, "icon-xs": 12, "icon-sm": 16, "icon-md": 20, "icon-lg": 24}
GLOW_STYLES = ("Dark Neon Lens", "Neon Wave")

# Elements that set their own text color. Their icons follow it, so an icon never blends into them.
# The doubled class lifts specificity above the zone rules (.navbar .icon and so on).
OWN_INK = (
	".btn.btn",
	".badge.badge",
	".indicator-pill.indicator-pill",
	".alert.alert",
	# Frappe 16 draws most buttons and badges with the espresso components.
	".es-button.es-button",
	".es-badge.es-badge",
)

# Which surfaces each color zone must stay readable on.
ZONES = {
	"--tm-icon-header": ("header_colour",),
	"--tm-icon-side": ("sidebar_colour",),
	"--tm-icon-page": ("background_colour", "content_background"),
}


class IconCss:
	def __init__(self, theme, animation: str | None = None):
		self.theme = theme
		self.animation = animation

	def variables(self) -> dict:
		out = {}
		scale = SIZE_SCALE.get(self.theme.get("icon_size"))
		if scale:
			out["--tm-icon-scale"] = scale
		stroke = WEIGHT_STROKE.get(self.theme.get("icon_weight"))
		if stroke:
			out["--tm-icon-weight"] = stroke
		colour = self._hex("icon_colour")
		for name, fields in ZONES.items():
			if colour and self._readable(colour, fields):
				out[name] = colour
		active = self._hex("active_icon_colour") or self._hex("primary_colour")
		if active and self._readable(active, ("sidebar_colour", "content_background")):
			out["--tm-icon-active"] = active
		return out

	def rules(self, variables: dict) -> list:
		rules = []
		if "--tm-icon-scale" in variables:
			rules.append(self._size_rule())
		if "--tm-icon-weight" in variables:
			rules.append("svg.icon { stroke-width: var(--tm-icon-weight); }")
		rules.extend(self._colour_rules(variables))
		if "--tm-icon-active" in variables:
			rules.append(
				".active-sidebar .icon, .form-tabs-list .nav-link.active .icon { --icon-stroke: var(--tm-icon-active); }"
			)
		rules.extend(self._motion_rules())
		return rules

	def _size_rule(self) -> str:
		sizes = " ".join(
			f"svg.{name} {{ width: calc({px}px * var(--tm-icon-scale)); height: calc({px}px * var(--tm-icon-scale)); }}"
			for name, px in FRAPPE_SIZES.items()
		)
		return sizes

	def _colour_rules(self, variables: dict) -> list:
		# Page first, then header and sidebar. At equal specificity the later rule wins inside the bars.
		rules = []
		if "--tm-icon-page" in variables:
			rules.append(".page-head .icon, .layout-main-section .icon { --icon-stroke: var(--tm-icon-page); }")
		if "--tm-icon-side" in variables:
			rules.append(".body-sidebar .icon { --icon-stroke: var(--tm-icon-side); }")
		if "--tm-icon-header" in variables:
			rules.append(".navbar .icon { --icon-stroke: var(--tm-icon-header); }")
		if rules:
			rules.append(", ".join(f"{name} .icon" for name in OWN_INK) + " { --icon-stroke: currentColor; }")
		return rules

	def _motion_rules(self) -> list:
		if not self.animation:
			return []
		hover = ".btn:hover .icon, .standard-sidebar-item:hover .icon, .nav-link:hover .icon"
		rules = [
			".icon { transition: transform 0.2s ease; }",
			f"{MOTION} {{ {hover} {{ transform: scale(1.12); }} }}",
		]
		if self.animation in GLOW_STYLES:
			rules.append(f".active-sidebar .icon {{ filter: drop-shadow(0 0 4px {accent(70)}); }}")
		return rules

	def _readable(self, colour: str, surfaces: tuple) -> bool:
		"""True when the colour reaches 3:1 on every set surface. An unset surface is not checked."""
		known = [self._hex(field) for field in surfaces if self._hex(field)]
		return bool(known) and all(contrast_ratio(colour, surface) >= MIN_CONTRAST for surface in known)

	def _hex(self, field) -> str | None:
		value = self.theme.get(field)
		return value if value and is_hex(value) else None
