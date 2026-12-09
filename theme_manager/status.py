"""Status colors that Frappe draws too dark on a dark desk.

Frappe dark mode paints the status dot with the dark tint of the label (--bg-green) and the
empty progress bar with a fixed gray. On a dark theme both nearly vanish into the row.
Found in a browser on the Purchase Order list.
"""

INDICATORS = (
	"green", "cyan", "blue", "orange", "yellow", "gray", "grey", "red",
	"pink", "darkgrey", "purple", "light-blue", "amber", "violet",
)


def dark_status_rules() -> list:
	"""Rules for a dark scheme. A light desk already reads well."""
	# The text-on tokens are the bright ones. The pill dot already uses them.
	dots = " ".join(f"--indicator-dot-{name}: var(--text-on-{name});" for name in INDICATORS)
	return [
		f'[data-theme="dark"] .indicator {{ {dots} }}',
		# A tint of the text color on the card color keeps the track visible on any dark theme.
		'[data-theme="dark"] .progress { background-color: color-mix(in srgb, var(--ink-gray-9) 24%, var(--surface-elevation-1)); }',
	]


# Frappe light pills that miss the 4.5 to 1 text contrast: label -> share of the original ink kept.
WEAK_LIGHT_PILLS = {"blue": 80, "cyan": 78, "light-blue": 80, "amber": 55}


def light_status_rules() -> list:
	"""Darken the text of the few light pills below AA. The dot and the fill stay as they are."""
	return [
		f".indicator-pill.{name} {{ color: color-mix(in srgb, var(--text-on-{name}) {share}%, #000); }}"
		for name, share in WEAK_LIGHT_PILLS.items()
	]
