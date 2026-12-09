import re

HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def is_hex(value) -> bool:
	return bool(value) and bool(HEX_RE.match(value))
