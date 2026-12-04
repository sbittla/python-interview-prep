def test_carts_independent(load):
    m = load("ex04_class_variable")
    a, b = m.Cart(), m.Cart()
    a.add("apple")
    a.add("pear")
    assert a.items == ["apple", "pear"] and b.items == []
    assert a.total_items() == 2 and b.total_items() == 0


def test_items_live_on_instance(load):
    m = load("ex04_class_variable")
    a = m.Cart()
    assert "items" in vars(a)
    assert "items" not in vars(m.Cart)


def test_created_counter_is_shared(load):
    m = load("ex04_class_variable")
    before = m.Cart.created
    m.Cart()
    m.Cart()
    assert m.Cart.created == before + 2


def test_buggy_cart_shares_list(load):
    m = load("ex04_class_variable")
    m.BuggyCart.items = []                 # reset the shared list for a clean check
    a, b = m.BuggyCart(), m.BuggyCart()
    a.add("apple")
    assert b.items == ["apple"] and b.total_items() == 1
