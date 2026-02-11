"""Top-level pytest configuration.

Move `pytest_plugins` here so pytest can discover plugin definitions at the
project root (required by newer pytest versions).
"""

pytest_plugins = ("singer_sdk.testing.pytest_plugin",)
