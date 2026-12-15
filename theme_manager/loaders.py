"""Loader styles for a theme: the spinner, the "Please wait" overlay and progress bars.

Frappe 16 draws its spinner (.es-spinner) with a mask and gradients. Each style here
clears that paint and draws its own shape in currentColor, so a spinner in a button
keeps the button text color. The overlay gets the same shape in the theme accent.
Anything that moves sits inside prefers-reduced-motion: no-preference.
"""

MOTION = "@media (prefers-reduced-motion: no-preference)"
SPINNER = ".es-spinner.es-spinner"
OVERLAY = ".freeze-message::before"
BOTH = f"{SPINNER}, {OVERLAY}"
TRACK = "color-mix(in srgb, currentColor 22%, transparent)"
DOT = "radial-gradient(circle closest-side, currentColor 92%, transparent)"
BAR = "linear-gradient(currentColor, currentColor)"


def ring() -> list:
	return [
		f"{BOTH} {{ border: 2px solid {TRACK}; border-top-color: currentColor; border-radius: 50%; }}",
		f"{MOTION} {{ @keyframes tm-spin {{ to {{ transform: rotate(360deg); }} }}"
		f" {BOTH} {{ animation: tm-spin 0.8s linear infinite; }} }}",
	]


def orbit() -> list:
	return [
		f"{BOTH} {{ border: 2px solid {TRACK}; border-radius: 50%; background-origin: border-box;"
		f" background-image: {DOT}; background-repeat: no-repeat; background-size: 26% 26%; background-position: 50% 0; }}",
		f"{MOTION} {{ @keyframes tm-orbit {{ to {{ transform: rotate(360deg); }} }}"
		f" {BOTH} {{ animation: tm-orbit 1.1s cubic-bezier(0.5, 0, 0.5, 1) infinite; }} }}",
	]


def pulse() -> list:
	return [
		f"{BOTH} {{ background-color: currentColor; border-radius: 50%; }}",
		f"{MOTION} {{ @keyframes tm-throb {{ 0%, 100% {{ transform: scale(0.55); opacity: 0.45; }}"
		f" 50% {{ transform: scale(1); opacity: 1; }} }}"
		f" {BOTH} {{ animation: tm-throb 1.1s ease-in-out infinite; }} }}",
	]


def dots() -> list:
	small, big = "18% 18%", "34% 34%"
	frames = " ".join(
		f"{at}% {{ background-size: {', '.join(big if i == lit else small for i in range(3))}; }}"
		for at, lit in ((0, 0), (33, 1), (66, 2), (100, 0))
	)
	return [
		f"{BOTH} {{ background-image: {DOT}, {DOT}, {DOT}; background-repeat: no-repeat;"
		f" background-position: 6% 50%, 50% 50%, 94% 50%; background-size: {small}, {small}, {small}; }}",
		f"{MOTION} {{ @keyframes tm-dots {{ {frames} }} {BOTH} {{ animation: tm-dots 1s linear infinite; }} }}",
	]


def bars() -> list:
	low, high = "16% 35%", "16% 100%"
	frames = " ".join(
		f"{at}% {{ background-size: {', '.join(high if i == lit else low for i in range(3))}; }}"
		for at, lit in ((0, 0), (33, 1), (66, 2), (100, 0))
	)
	return [
		f"{BOTH} {{ background-image: {BAR}, {BAR}, {BAR}; background-repeat: no-repeat;"
		f" background-position: 10% 50%, 50% 50%, 90% 50%; background-size: {low}, {low}, {low}; }}",
		f"{MOTION} {{ @keyframes tm-bars {{ {frames} }} {BOTH} {{ animation: tm-bars 0.9s ease-in-out infinite; }} }}",
	]


BUILDERS = {"Ring": ring, "Dots": dots, "Pulse": pulse, "Bars": bars, "Orbit": orbit}
STYLES = tuple(BUILDERS)


def loader_rules(style, animated: bool = True) -> list:
	"""CSS rules for a loader style name. A blank or unknown name gives no rules.

	With animated off (the Animations setting), the loader keeps its shape and holds still.
	"""
	builder = BUILDERS.get(style)
	if not builder:
		return []
	rules = _base() + builder()
	return rules if animated else [rule for rule in rules if not rule.startswith(MOTION)]


def _base() -> list:
	"""Shared by every style: clear Frappe's paint, size and tint the overlay, theme the bars."""
	return [
		f"{BOTH} {{ background-image: none; -webkit-mask: none; mask: none; animation: none; box-sizing: border-box; }}",
		f"{OVERLAY} {{ content: ''; display: block; width: 32px; height: 32px; margin: 0 auto 14px; color: var(--primary); }}",
		"#freeze .freeze-message-container { background-color: var(--bg-color); color: var(--text-color); }",
		".progress.progress { background-color: color-mix(in srgb, var(--primary) 16%, var(--fg-color)); border-radius: 999px; }",
		".progress-bar:not(.progress-bar-success):not(.progress-bar-danger):not(.progress-bar-warning) { background-color: var(--primary); }",
	]
