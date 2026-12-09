from theme_manager.patches import refresh_prebuilt_themes


def execute():
	"""Bring the four background-color themes and the selected-row fix up to date."""
	refresh_prebuilt_themes.execute()
