from tests.core.test_selected_by_default import TestTap

tap = TestTap(config={}, catalog={"streams": []}, parse_env_config=False)
for name, s in tap.streams.items():
    md = s._metadata
    print(name, "tap_input_catalog_set=", s._tap_input_catalog is not None,
          "_metadata_exists=", md is not None,
          "root.selected=", getattr(md.root, 'selected', None) if md else None,
          "root.selected_by_default=", getattr(md.root, 'selected_by_default', None) if md else None,
          "selected=", s.selected)
