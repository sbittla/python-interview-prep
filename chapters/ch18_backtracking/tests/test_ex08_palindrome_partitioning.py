import pytest


def test_examples(load):
    m = load("ex08_palindrome_partitioning")
    assert m.solve("aab") == [["a", "a", "b"], ["aa", "b"]]
    assert m.solve("a") == [["a"]]


@pytest.mark.parametrize("s", ["abba", "racecar", "aabbaa", "abc"])
def test_matches_brute_force(load, s):
    m = load("ex08_palindrome_partitioning")
    got = m.solve(s)
    assert sorted(got) == sorted(m.brute_force(s))
    assert all("".join(p) == s and all(x == x[::-1] for x in p) for p in got)


def test_all_same_letter(load):
    m = load("ex08_palindrome_partitioning")
    assert len(m.solve("a" * 10)) == 2 ** 9


def test_random_against_brute_force(load):
    import random
    m = load("ex08_palindrome_partitioning")
    rng = random.Random(8)
    for _ in range(100):
        s = "".join(rng.choice("ab") for _ in range(rng.randint(1, 9)))
        assert sorted(m.solve(s)) == sorted(m.brute_force(s)), s


def test_order_is_by_cut_position(load):
    m = load("ex08_palindrome_partitioning")
    assert m.solve("abba") == [["a", "b", "b", "a"], ["a", "bb", "a"], ["abba"]]
