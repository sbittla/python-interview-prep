def base():
    return {"db": {"host": "localhost", "port": 5432}, "tags": {"env": ["dev"]}}


def test_original_untouched(load):
    m = load("ex02_shallow_copy")
    cfg = base()
    new = m.solve(cfg, "db", "port", 6543)
    assert new["db"]["port"] == 6543
    assert cfg == base()


def test_nested_values_not_shared(load):
    m = load("ex02_shallow_copy")
    cfg = base()
    new = m.solve(cfg, "db", "port", 1)
    assert new["db"] is not cfg["db"]
    new["tags"]["env"].append("prod")
    assert cfg["tags"]["env"] == ["dev"]


def test_new_section_and_empty_config(load):
    m = load("ex02_shallow_copy")
    cfg = base()
    new = m.solve(cfg, "cache", "ttl", 60)
    assert new["cache"] == {"ttl": 60} and "cache" not in cfg
    assert m.solve({}, "a", "b", 1) == {"a": {"b": 1}}


def test_buggy_version_leaks(load):
    m = load("ex02_shallow_copy")
    cfg = base()
    m.buggy_with_override(cfg, "db", "port", 6543)
    assert cfg["db"]["port"] == 6543
