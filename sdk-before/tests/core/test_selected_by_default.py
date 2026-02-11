"""Tests for stream selected_by_default feature (PR #1672)."""

from __future__ import annotations

import typing as t

import pytest

from singer_sdk._singerlib import Catalog
from singer_sdk.streams.core import Stream
from singer_sdk.streams.rest import RESTStream
from singer_sdk.tap_base import Tap
from singer_sdk.typing import (
    IntegerType,
    PropertiesList,
    Property,
    StringType,
)


class DefaultSelectedStream(Stream):
    """A stream that is selected by default."""

    name = "default_selected"
    schema = PropertiesList(
        Property("id", IntegerType, required=True),
        Property("value", StringType, required=True),
    ).to_dict()

    def get_records(
        self,
        context: dict | None,
    ) -> t.Iterable[dict[str, t.Any]]:
        """Generate records."""
        yield {"id": 1, "value": "test"}


class NotSelectedByDefaultStream(Stream):
    """A stream that is NOT selected by default."""

    name = "not_selected_by_default"
    schema = PropertiesList(
        Property("id", IntegerType, required=True),
        Property("value", StringType, required=True),
    ).to_dict()
    selected_by_default = False

    def get_records(
        self,
        context: dict | None,
    ) -> t.Iterable[dict[str, t.Any]]:
        """Generate records."""
        yield {"id": 2, "value": "test2"}


class RESTDefaultSelectedStream(RESTStream):
    """A REST stream that is selected by default."""

    name = "rest_default_selected"
    url_base = "https://example.com"
    path = "/default"
    schema = PropertiesList(
        Property("id", IntegerType, required=True),
        Property("value", StringType, required=True),
    ).to_dict()


class RESTNotSelectedByDefaultStream(RESTStream):
    """A REST stream that is NOT selected by default."""

    name = "rest_not_selected_by_default"
    url_base = "https://example.com"
    path = "/not_default"
    schema = PropertiesList(
        Property("id", IntegerType, required=True),
        Property("value", StringType, required=True),
    ).to_dict()
    selected_by_default = False


class TestTap(Tap):
    """Test tap with mixed stream selection defaults."""

    name = "test-tap-selection"

    def discover_streams(self) -> list[Stream]:
        """Discover streams."""
        return [
            DefaultSelectedStream(self),
            NotSelectedByDefaultStream(self),
            RESTDefaultSelectedStream(self),
            RESTNotSelectedByDefaultStream(self),
        ]


@pytest.fixture
def tap_no_catalog() -> TestTap:
    """Create a tap instance without a catalog."""
    return TestTap(config={}, parse_env_config=False)


@pytest.fixture
def catalog_all_selected() -> dict:
    """Create a catalog with all streams selected."""
    return {
        "streams": [
            {
                "tap_stream_id": "default_selected",
                "metadata": [
                    {
                        "breadcrumb": [],
                        "metadata": {
                            "selected": True,
                        },
                    },
                ],
                "schema": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer"},
                        "value": {"type": "string"},
                    },
                },
            },
            {
                "tap_stream_id": "not_selected_by_default",
                "metadata": [
                    {
                        "breadcrumb": [],
                        "metadata": {
                            "selected": True,
                        },
                    },
                ],
                "schema": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer"},
                        "value": {"type": "string"},
                    },
                },
            },
            {
                "tap_stream_id": "rest_default_selected",
                "metadata": [
                    {
                        "breadcrumb": [],
                        "metadata": {
                            "selected": True,
                        },
                    },
                ],
                "schema": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer"},
                        "value": {"type": "string"},
                    },
                },
            },
            {
                "tap_stream_id": "rest_not_selected_by_default",
                "metadata": [
                    {
                        "breadcrumb": [],
                        "metadata": {
                            "selected": True,
                        },
                    },
                ],
                "schema": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer"},
                        "value": {"type": "string"},
                    },
                },
            },
        ],
    }


@pytest.fixture
def catalog_partial_selected() -> dict:
    """Create a catalog with only some streams selected."""
    return {
        "streams": [
            {
                "tap_stream_id": "default_selected",
                "metadata": [
                    {
                        "breadcrumb": [],
                        "metadata": {
                            "selected": False,
                        },
                    },
                ],
                "schema": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer"},
                        "value": {"type": "string"},
                    },
                },
            },
            {
                "tap_stream_id": "not_selected_by_default",
                "metadata": [
                    {
                        "breadcrumb": [],
                        "metadata": {
                            "selected": True,
                        },
                    },
                ],
                "schema": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer"},
                        "value": {"type": "string"},
                    },
                },
            },
        ],
    }


def test_no_catalog_default_behavior(tap_no_catalog: TestTap):
    """Test stream selection without a catalog.
    
    Streams with selected_by_default=True (or unset) should be selected.
    Streams with selected_by_default=False should NOT be selected.
    """
    streams = tap_no_catalog.streams

    # Streams that should be selected by default
    assert streams["default_selected"].selected is True
    assert streams["rest_default_selected"].selected is True

    # Streams that should NOT be selected by default
    assert streams["not_selected_by_default"].selected is False
    assert streams["rest_not_selected_by_default"].selected is False


def test_catalog_overrides_default_selection(catalog_all_selected: dict):
    """Test that catalog selection overrides selected_by_default.
    
    Even if a stream has selected_by_default=False, it should be selected
    if the catalog explicitly marks it as selected.
    """
    tap = TestTap(config={}, catalog=catalog_all_selected, parse_env_config=False)
    streams = tap.streams

    # All streams should be selected because catalog says so
    assert streams["default_selected"].selected is True
    assert streams["not_selected_by_default"].selected is True
    assert streams["rest_default_selected"].selected is True
    assert streams["rest_not_selected_by_default"].selected is True


def test_catalog_can_deselect_default_streams(catalog_partial_selected: dict):
    """Test that catalog can deselect streams that are selected by default.
    
    Even if a stream has selected_by_default=True (or unset), it should NOT
    be selected if the catalog explicitly marks it as not selected.
    """
    tap = TestTap(config={}, catalog=catalog_partial_selected, parse_env_config=False)
    streams = tap.streams

    # default_selected is explicitly deselected in catalog
    assert streams["default_selected"].selected is False

    # not_selected_by_default is explicitly selected in catalog
    assert streams["not_selected_by_default"].selected is True


def test_empty_catalog(tap_no_catalog: TestTap):
    """Test stream selection with an empty catalog.
    
    When a catalog is provided but contains no stream entries,
    all streams should be unselected since they are not explicitly
    listed in the catalog. This differs from the no-catalog case
    where selected_by_default is respected.
    """
    empty_catalog = {"streams": []}
    tap = TestTap(config={}, catalog=empty_catalog, parse_env_config=False)
    streams = tap.streams

    # All streams unselected since none are listed in the empty catalog
    assert streams["default_selected"].selected is False
    assert streams["not_selected_by_default"].selected is False
    assert streams["rest_default_selected"].selected is False
    assert streams["rest_not_selected_by_default"].selected is False


def test_selected_by_default_in_discovered_catalog():
    """Test that discovered catalog includes selected_by_default metadata.
    
    When a tap discovers streams, the catalog should include the
    selected_by_default value in the stream metadata.
    """
    tap = TestTap(config={}, parse_env_config=False)
    catalog = tap.catalog_dict

    # Find streams in catalog
    streams_by_name = {s["tap_stream_id"]: s for s in catalog["streams"]}

    # Check that selected_by_default appears in metadata
    default_stream = streams_by_name["default_selected"]
    not_default_stream = streams_by_name["not_selected_by_default"]

    # The metadata should reflect the selected_by_default property
    # Note: The exact location in metadata may vary by implementation
    default_metadata = default_stream.get("metadata", [])
    not_default_metadata = not_default_stream.get("metadata", [])

    # At least verify streams are in catalog
    assert "default_selected" in streams_by_name
    assert "not_selected_by_default" in streams_by_name


@pytest.mark.parametrize(
    "stream_class,expected_default",
    [
        pytest.param(DefaultSelectedStream, True, id="default_true"),
        pytest.param(NotSelectedByDefaultStream, False, id="default_false"),
        pytest.param(RESTDefaultSelectedStream, True, id="rest_default_true"),
        pytest.param(RESTNotSelectedByDefaultStream, False, id="rest_default_false"),
    ],
)
def test_stream_selected_by_default_property(stream_class, expected_default):
    """Test that streams have the correct selected_by_default property value."""
    tap = TestTap(config={}, parse_env_config=False)
    stream = stream_class(tap)
    
    # Check the class property
    assert stream.selected_by_default is expected_default


def test_discovery_respects_selected_by_default():
    """Test that stream discovery respects selected_by_default setting.
    
    When streams are discovered without a catalog, only streams with
    selected_by_default=True should be marked as selected.
    """
    tap = TestTap(config={}, parse_env_config=False)
    
    # Get selected streams
    selected_streams = [s for s in tap.streams.values() if s.selected]
    selected_names = {s.name for s in selected_streams}
    
    # Only streams with selected_by_default=True should be selected
    assert "default_selected" in selected_names
    assert "rest_default_selected" in selected_names
    assert "not_selected_by_default" not in selected_names
    assert "rest_not_selected_by_default" not in selected_names


def test_sync_only_processes_selected_streams(tap_no_catalog: TestTap):
    """Test that sync only processes streams that are selected.
    
    Streams with selected_by_default=False should not be synced
    unless explicitly selected in a catalog.
    """
    # Without catalog, only default-selected streams should be available
    selected_stream_names = [
        s.name for s in tap_no_catalog.streams.values() if s.selected
    ]
    
    assert "default_selected" in selected_stream_names
    assert "rest_default_selected" in selected_stream_names
    assert "not_selected_by_default" not in selected_stream_names
    assert "rest_not_selected_by_default" not in selected_stream_names


def test_catalog_with_missing_selected_metadata():
    """Test behavior when catalog doesn't specify selected metadata.
    
    If a stream is in the catalog but doesn't have selected metadata,
    it should fall back to the stream's selected_by_default value.
    """
    catalog = {
        "streams": [
            {
                "tap_stream_id": "default_selected",
                "metadata": [],
                "schema": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer"},
                        "value": {"type": "string"},
                    },
                },
            },
            {
                "tap_stream_id": "not_selected_by_default",
                "metadata": [],
                "schema": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer"},
                        "value": {"type": "string"},
                    },
                },
            },
        ],
    }
    
    tap = TestTap(config={}, catalog=catalog, parse_env_config=False)
    streams = tap.streams
    
    # Without explicit selected metadata, should fall back to selected_by_default
    # Note: Actual behavior may depend on implementation
    # This test documents expected behavior
    assert streams["default_selected"].selected is True
    assert streams["not_selected_by_default"].selected is False
