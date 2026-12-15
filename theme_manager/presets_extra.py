"""More pre-built themes, in the same shape as presets.py.

Each palette keeps the page background, the content surface, the header and the sidebar
visibly different, and keeps text readable on all of them.
"""

from theme_manager.preset_base import LIGHT_STATUS, MODERN_BASE

EXTRA_PRESETS = [
	{
		"theme_name": "AURI - 012",
		"theme_code": "sky_blue",
		"description": "Light desk with a sky blue header and blue buttons",
		"theme_type": "Light",
		"config": {
			"animation_style": "Glide",
			"loader_style": "Dots",
			"icon_colour": "#0369A1",
			"icon_weight": "Normal",
			**MODERN_BASE,
			**LIGHT_STATUS,
			"primary_colour": "#0369A1",
			"secondary_colour": "#BAE6FD",
			"background_colour": "#F0F9FF",
			"content_background": "#FFFFFF",
			"form_background": "#F5FBFF",
			"header_colour": "#7DD3FC",
			"sidebar_colour": "#E0F2FE",
			"text_colour": "#0C4A6E",
			"secondary_text": "#475569",
			"button_colour": "#0369A1",
			"link_colour": "#0369A1",
			"border_colour": "#B6DCF0",
			"highlight_colour": "#BAE6FD",
		},
	},
]
