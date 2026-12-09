from theme_manager.install import seed_themes


def execute():
	"""Add the four background-color themes. Existing themes are left alone."""
	seed_themes()
