def test_fresh_list_each_call(load):
    m = load("ex01_mutable_default")
    assert m.solve("python") == ["python"]
    assert m.solve("sql") == ["sql"]
    assert m.solve.__defaults__ == (None,)


def test_explicit_list_is_mutated_and_returned(load):
    m = load("ex01_mutable_default")
    tags = ["a"]
    out = m.solve("x", tags)
    assert out is tags and tags == ["a", "x"]


def test_empty_list_argument_is_used_not_replaced(load):
    # `if not tags:` instead of `if tags is None:` would silently drop the caller's list.
    m = load("ex01_mutable_default")
    tags: list[str] = []
    assert m.solve("x", tags) is tags and tags == ["x"]


def test_buggy_version_shares_state(load):
    m = load("ex01_mutable_default")
    first = m.buggy_add_tag("a")
    second = m.buggy_add_tag("b")
    assert first is second and second[-2:] == ["a", "b"]
