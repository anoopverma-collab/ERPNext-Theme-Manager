"""Animation styles for a theme.

Each style is a fixed block of CSS. Nothing from the database is written into it
except the style name, which must match one of STYLES. The accent is the theme's
own --primary, so every style follows the palette.

Scope: navbar, sidebar, buttons, tabs, cards and dialogs. Forms, lists and
reports are left calm so data entry is not distracting. Anything that moves sits
inside prefers-reduced-motion: no-preference.
"""

CARDS = (".frappe-card", ".widget", '[data-page-route="Workspaces"] .widget')
MOTION = "@media (prefers-reduced-motion: no-preference)"
# Frappe 16 draws buttons as .es-button. Older markup uses .btn. Cover both.
BUTTONS = (".btn", ".es-button")
PRIMARY_BUTTONS = (".btn.btn-primary", '.es-button[data-variant="solid"]')
PRIMARY_ACTION = (".page-head .btn.btn-primary", ".page-head .es-button.primary-action")


def on(selectors, suffix: str = "") -> str:
	"""Join selectors, adding the suffix to EACH one. f"{a}:hover" would only reach the last."""
	return ", ".join(f"{selector}{suffix}" for selector in selectors)


def accent(percent: int) -> str:
	return f"color-mix(in srgb, var(--primary) {percent}%, transparent)"


def neon_wave() -> list:
	a = accent
	return [
		f"{on(PRIMARY_BUTTONS)} {{ box-shadow: 0 0 0 1px {a(60)}, 0 0 14px {a(40)}; }}",
		f".btn.btn-default:hover, .es-button:not([data-variant=\"solid\"]):hover {{ box-shadow: 0 0 0 1px {a(60)}, 0 0 10px {a(30)}; }}",
		f"{on(CARDS, ':hover')} {{ border-color: {a(70)}; box-shadow: 0 0 16px {a(25)}; }}",
		# A thin wave line painted on the navbar itself, so no positioning is needed.
		".navbar { background-image: linear-gradient(90deg, transparent, var(--primary), transparent);"
		" background-size: 50% 2px; background-repeat: repeat-x; background-position: 0 100%; }",
		f"{MOTION} {{ @keyframes tm-wave {{ from {{ background-position: 0 100%; }} to {{ background-position: 100% 100%; }} }}"
		" .navbar { animation: tm-wave 6s linear infinite; } }",
	]


def spotlight() -> list:
	# The loader sets --tm-x and --tm-y while the pointer moves over a card or button.
	return [
		f"{on(CARDS + BUTTONS, ':hover')} {{ background-image: "
		f"radial-gradient(220px circle at var(--tm-x, 50%) var(--tm-y, 50%), {accent(18)}, transparent 70%); }}",
	]


def floating_button() -> list:
	return [
		f"{on(BUTTONS)} {{ transition: transform 0.2s ease, box-shadow 0.2s ease; }}",
		f"{MOTION} {{ {on(BUTTONS, ':hover')} {{ transform: translateY(-2px); box-shadow: 0 8px 18px rgba(0, 0, 0, 0.16); }}"
		f" {on(BUTTONS, ':active')} {{ transform: translateY(0) scale(0.98); box-shadow: 0 2px 6px rgba(0, 0, 0, 0.14); }}"
		" @keyframes tm-float { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-3px); } }"
		f" {on(PRIMARY_ACTION)} {{ animation: tm-float 3.4s ease-in-out infinite; }}"
		f" {on(PRIMARY_ACTION, ':hover')} {{ animation-play-state: paused; }} }}",
	]


def liquid_glass() -> list:
	glass = "backdrop-filter: blur(16px) saturate(1.5); -webkit-backdrop-filter: blur(16px) saturate(1.5);"
	rim = "inset 0 1px 0 rgba(255, 255, 255, 0.45)"
	return [
		# Colour for the glass to blur: soft pools of the accent behind the page.
		"body { background-image: radial-gradient(900px 500px at 10% -10%, "
		f"{accent(24)}, transparent), radial-gradient(700px 480px at 100% 0, {accent(14)}, transparent); "
		"background-attachment: fixed; }",
		".page-container, [data-page-route=\"Workspaces\"] .layout-main-section { background-color: transparent; }",
		f".navbar, .body-sidebar {{ background-color: color-mix(in srgb, var(--navbar-bg) 62%, transparent); {glass} }}",
		f"{on(CARDS)}, .modal-content, .dropdown-menu {{ "
		f"background-color: color-mix(in srgb, var(--fg-color) 70%, transparent); {glass} "
		f"border: 1px solid color-mix(in srgb, #fff 40%, var(--border-color)); "
		f"box-shadow: {rim}, 0 8px 24px rgba(0, 0, 0, 0.08); }}",
		f"{on(BUTTONS)} {{ transition: transform 0.2s ease, background-color 0.2s ease; }}",
		f"{MOTION} {{ {on(BUTTONS, ':hover')} {{ transform: translateY(-1px); }} }}",
	]


def dark_neon_lens() -> list:
	a = accent
	return [
		f".navbar {{ border-bottom-color: {a(70)}; box-shadow: 0 1px 14px {a(35)}; }}",
		f".form-control:focus, {on(BUTTONS, ':focus-visible')}, .nav-link:focus-visible {{ outline: none; "
		f"border-color: var(--primary); box-shadow: 0 0 0 1px var(--primary), 0 0 18px {a(55)}; }}",
		f"{on(PRIMARY_BUTTONS)} {{ box-shadow: 0 0 12px {a(50)}; }}",
		f"{on(CARDS, ':hover')} {{ border-color: {a(65)}; box-shadow: 0 0 0 1px {a(40)}, 0 0 22px {a(22)}; }}",
		f".form-tabs-list .nav-link.active {{ text-shadow: 0 0 10px {a(70)}; }}",
		f"{MOTION} {{ @keyframes tm-lens {{ 0%, 100% {{ box-shadow: 0 0 0 0 {a(45)}, 0 0 12px {a(50)}; }}"
		f" 50% {{ box-shadow: 0 0 0 8px transparent, 0 0 18px {a(65)}; }} }}"
		f" {on(PRIMARY_ACTION)} {{ animation: tm-lens 2.6s ease-out infinite; }} }}",
	]


def bounce() -> list:
	spring = "cubic-bezier(0.34, 1.56, 0.64, 1)"
	return [
		f"{on(BUTTONS)}, .form-tabs-list .nav-link, {on(CARDS)} {{ transition: transform 0.3s {spring}; }}",
		f"{MOTION} {{ {on(BUTTONS, ':hover')} {{ transform: translateY(-2px) scale(1.04); }}"
		f" {on(BUTTONS, ':active')} {{ transform: scale(0.94); }}"
		" .form-tabs-list .nav-link:hover { transform: translateY(-1px); }"
		f" {on(CARDS, ':hover')} {{ transform: translateY(-3px); }}"
		" @keyframes tm-pop { 0% { transform: scale(0.92); opacity: 0; } 60% { transform: scale(1.03); opacity: 1; }"
		" 100% { transform: scale(1); } }"
		" .modal.show .modal-content { animation: tm-pop 0.35s ease-out; } }",
	]


def aurora() -> list:
	a = accent
	return [
		# Soft bands of the accent over the navbar. The bands stay faint so header text keeps its contrast.
		f".navbar {{ background-image: linear-gradient(100deg, transparent 0%, {a(24)} 25%, transparent 50%, {a(18)} 75%, transparent 100%);"
		" background-size: 200% 100%; }",
		f".body-sidebar {{ background-image: linear-gradient(180deg, {a(14)}, transparent 40%); }}",
		f"{MOTION} {{ @keyframes tm-aurora {{ from {{ background-position: 0 0; }} to {{ background-position: 200% 0; }} }}"
		" .navbar { animation: tm-aurora 16s linear infinite; } }",
	]


def shimmer() -> list:
	sweep = "linear-gradient(110deg, transparent 35%, rgba(255, 255, 255, 0.35) 50%, transparent 65%)"
	return [
		f"{MOTION} {{ @keyframes tm-shimmer {{ from {{ background-position: 150% 0; }} to {{ background-position: -50% 0; }} }}"
		f" {on(PRIMARY_BUTTONS + CARDS, ':hover')} {{ background-image: {sweep};"
		" background-size: 250% 100%; background-repeat: no-repeat; animation: tm-shimmer 0.9s ease; } }",
	]


def ripple() -> list:
	wave = f"radial-gradient(circle, {accent(38)} 0, {accent(38)} 40%, transparent 41%)"
	return [
		f"{MOTION} {{ @keyframes tm-ripple {{ from {{ background-size: 0% 0%; }} to {{ background-size: 320% 320%; }} }}"
		f" {on(BUTTONS, ':active')}, {on(BUTTONS, ':focus:not(:focus-visible)')}, .form-tabs-list .nav-link:active"
		f" {{ background-image: {wave}; background-repeat: no-repeat; background-position: center; animation: tm-ripple 0.5s ease-out; }} }}",
	]


def slide_reveal() -> list:
	# No fill-mode "forwards": a finished animation must leave no transform behind.
	delays = " ".join(
		f"{on(CARDS, f':nth-child({i})')} {{ animation-delay: {i * 45}ms; }}"
		for i in range(2, 9)
	)
	return [
		f"{MOTION} {{ @keyframes tm-rise {{ from {{ opacity: 0; transform: translateY(14px); }} to {{ opacity: 1; transform: none; }} }}"
		" @keyframes tm-fade { from { opacity: 0; } to { opacity: 1; } }"
		" .layout-main-section { animation: tm-fade 0.3s ease; }"
		f" {on(CARDS)} {{ animation: tm-rise 0.45s ease backwards; }}"
		f" .modal.show .modal-dialog {{ animation: tm-rise 0.3s ease; }} {delays} }}",
	]


def soft_pulse() -> list:
	a = accent
	return [
		f"{MOTION} {{ @keyframes tm-breathe {{ 0%, 100% {{ box-shadow: 0 0 0 0 {a(0)}, 0 0 6px {a(25)}; }}"
		f" 50% {{ box-shadow: 0 0 0 5px {a(12)}, 0 0 16px {a(45)}; }} }}"
		f" {on(PRIMARY_ACTION)}, .notifications-unseen {{ animation: tm-breathe 3.2s ease-in-out infinite; }}"
		f" {on(PRIMARY_ACTION, ':hover')} {{ animation-play-state: paused; }} }}",
	]


def glide() -> list:
	underline = "linear-gradient(var(--primary), var(--primary))"
	return [
		f".form-tabs-list .nav-link {{ background-image: {underline}; background-repeat: no-repeat;"
		" background-position: 0 100%; background-size: 0 2px; transition: background-size 0.3s ease, color 0.2s ease; }",
		".form-tabs-list .nav-link:hover, .form-tabs-list .nav-link.active { background-size: 100% 2px; }",
		f".standard-sidebar-item, {on(BUTTONS)} {{ transition: transform 0.25s ease, background-color 0.2s ease; }}",
		f"{MOTION} {{ .standard-sidebar-item:hover {{ transform: translateX(3px); }} {on(BUTTONS, ':hover')} {{ transform: translateY(-1px); }} }}",
	]


BUILDERS = {
	"Neon Wave": neon_wave,
	"Spotlight": spotlight,
	"Floating Button": floating_button,
	"Liquid Glass": liquid_glass,
	"Dark Neon Lens": dark_neon_lens,
	"Bounce": bounce,
	"Aurora": aurora,
	"Shimmer": shimmer,
	"Ripple": ripple,
	"Slide Reveal": slide_reveal,
	"Soft Pulse": soft_pulse,
	"Glide": glide,
}
STYLES = tuple(BUILDERS)


def effect_rules(style) -> list:
	"""CSS rules for a style name. A blank or unknown name gives no rules."""
	builder = BUILDERS.get(style)
	return builder() if builder else []
