"""Custom font support (FRD: Assets).

A font is only used when an administrator allows it and the file passes every
check. The URL goes into a stylesheet, so it must match a strict pattern.
"""

import re

import frappe
from frappe import _

CUSTOM_FONT_NAME = "TM Custom Font"
CUSTOM_FONT_STACK = f'"{CUSTOM_FONT_NAME}", sans-serif'
FONT_EXTENSIONS = (".woff2", ".woff", ".ttf", ".otf")
MAX_FONT_BYTES = 2 * 1024 * 1024
# Public files only, with a plain file name: no spaces, quotes, brackets or path tricks.
FONT_URL_RE = re.compile(r"^/files/[A-Za-z0-9_.\-]+$")


def usable_font_url(url) -> str | None:
	"""The URL if it is safe to put in CSS, else None."""
	if url and FONT_URL_RE.match(url) and url.lower().endswith(FONT_EXTENSIONS) and ".." not in url:
		return url
	return None


def font_face_rule(url: str) -> str:
	return f'@font-face {{ font-family: "{CUSTOM_FONT_NAME}"; src: url("{url}"); font-display: swap; }}'


def validate_font_file(url: str, settings):
	"""Raise when a font may not be attached. Called when a theme is saved."""
	if not (settings.allow_upload and settings.allow_custom_fonts):
		frappe.throw(_("Custom fonts are not allowed. Turn on Allow Upload and Allow Custom Fonts first."))
	if not usable_font_url(url):
		frappe.throw(
			_("Use a public .woff2, .woff, .ttf or .otf file with a plain name (letters, digits, - _ .)."),
			title=_("Invalid Font File"),
		)
	file = frappe.db.get_value("File", {"file_url": url}, ["is_private", "file_size"], as_dict=True)
	if not file:
		frappe.throw(_("The font file {0} was not found.").format(frappe.bold(url)))
	if file.is_private:
		frappe.throw(_("The font file must be public so every user can load it."))
	if (file.file_size or 0) > MAX_FONT_BYTES:
		frappe.throw(_("The font file is larger than {0} MB.").format(MAX_FONT_BYTES // (1024 * 1024)))
