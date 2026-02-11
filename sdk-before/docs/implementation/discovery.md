# Catalog Discovery

All taps developed using the SDK will automatically support `discovery` as a base
capability, which is the process of generating and emitting a catalog that describes the
available streams and stream types.

The catalog generated is automatically populated by a small number of developer inputs. Most
importantly:

- `Tap.discover_streams()` - Should return a list of available "discovered" streams.
- `Stream.schema` or `Stream.schema_filepath` - The JSON Schema definition of each stream,
provided either directly as a Python `dict` or indirectly as a `.json` filepath.
- `Stream.primary_keys` - a list of strings indicating the primary key(s) of the stream.
- `Stream.replication_key` - a single string indicating the name of the stream's replication
key (if applicable).
- `Stream.selected_by_default` - a boolean indicating whether the stream should be selected
by default when no input catalog is provided (defaults to `True`).

## Stream Selection

When a Tap is run without an input catalog, the SDK respects the `selected_by_default`
property on each stream to determine initial selection. This allows tap developers to
specify that some streams should be discoverable but not enabled by default.

### Use Cases for `selected_by_default = False`

- **Premium API endpoints** that may require higher tier access
- **Streams with higher billing costs** or large data volumes
- **Deprecated streams** that should not be used in new projects
- **Internal-only streams** that should not be exposed to users

### Example

```python
class HighVolumeStream(Stream):
    """A high-volume stream that requires explicit opt-in."""
    
    name = "high_volume_data"
    selected_by_default = False  # Users must explicitly select this
    # ... rest of stream configuration
```

### Behavior Summary

| Scenario | Stream Selected? |
|----------|------------------|
| No catalog provided, `selected_by_default=True` | ✓ Selected |
| No catalog provided, `selected_by_default=False` | ✗ Not selected |
| Catalog provided with stream, `selected=True` | ✓ Selected |
| Catalog provided with stream, `selected=False` | ✗ Not selected |
| Catalog provided with stream, no explicit `selected` metadata | Uses `selected_by_default` value |
| Catalog provided but stream not listed | ✗ Not selected |

## Additional Discovery Mode References

- See the [Dev Guide](../dev_guide.md) and [Code Samples](../code_samples.md) for more
information on working with dynamic stream schemas.
- [Singer Spec: Discovery (meltano.com)](https://hub.meltano.com/singer/spec#discovery-mode)
- [Singer Spec: Discovery (singer-io)](https://github.com/singer-io/getting-started/blob/master/docs/DISCOVERY_MODE.md)
