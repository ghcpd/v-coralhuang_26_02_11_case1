"""Top-level conftest used to register pytest plugins required by the test suite.

This file was created to satisfy modern pytest requirements that `pytest_plugins`
be declared only at the project root conftest (not in subpackage conftests).
"""

pytest_plugins = ("singer_sdk.testing.pytest_plugin",)
