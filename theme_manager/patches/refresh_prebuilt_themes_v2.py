from theme_manager.patches.refresh_prebuilt_themes import execute as refresh_prebuilt_themes


def execute():
	"""Add Form Background to the pre-built themes that now define it."""
	refresh_prebuilt_themes()
