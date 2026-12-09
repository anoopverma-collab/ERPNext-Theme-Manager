"""Colour helpers: CSS colour mixing and WCAG contrast. Pure functions, no Frappe."""


def mix(colour: str, percent: int, base: str) -> str:
	return f"color-mix(in srgb, {colour} {percent}%, {base})"


def ink_scope(var: str) -> str:
	"""Declarations that make every text token inside an element use one readable colour."""
	soft = f"color-mix(in srgb, var({var}) 72%, transparent)"
	strong = {f"--ink-gray-{n}": f"var({var})" for n in (9, 8, 7)}
	strong.update({"--text-color": f"var({var})", "--heading-color": f"var({var})"})
	strong.update({"--icon-stroke": f"var({var})", "color": f"var({var})"})
	muted = {f"--ink-gray-{n}": soft for n in (6, 5)}
	muted.update({"--text-muted": soft, "--text-light": soft})
	return " ".join(f"{name}: {value};" for name, value in {**strong, **muted}.items())


def luminance(colour: str) -> float:
	"""WCAG relative luminance of a #RGB or #RRGGBB colour."""
	digits = colour.lstrip("#")
	if len(digits) == 3:
		digits = "".join(ch * 2 for ch in digits)
	channels = [int(digits[i : i + 2], 16) / 255 for i in (0, 2, 4)]
	linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
	return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def is_dark(colour: str) -> bool:
	# 0.179 is where black and white text have equal contrast.
	return luminance(colour) < 0.179


def contrast_ink(background: str) -> str:
	return "#FFFFFF" if is_dark(background) else "#111827"


def contrast_ratio(first: str, second: str) -> float:
	lighter, darker = sorted((luminance(first), luminance(second)), reverse=True)
	return (lighter + 0.05) / (darker + 0.05)
