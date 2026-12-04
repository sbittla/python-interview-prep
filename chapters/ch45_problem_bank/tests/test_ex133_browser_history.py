import random

NAME = "ex133_browser_history"


class Model:
    """Reference: rebuild the list with slicing on every visit."""

    def __init__(self, home):
        self.pages, self.cur = [home], 0

    def visit(self, url):
        self.pages = self.pages[:self.cur + 1] + [url]
        self.cur += 1

    def back(self, k):
        self.cur = max(0, self.cur - k)
        return self.pages[self.cur]

    def forward(self, k):
        self.cur = min(len(self.pages) - 1, self.cur + k)
        return self.pages[self.cur]


def model_run(ops, args):
    obj = Model(*args[0])
    return [None] + [getattr(obj, op)(*a) for op, a in zip(ops[1:], args[1:])]


def test_examples(load):
    m = load(NAME)
    ops = ["BrowserHistory", "visit", "visit", "back", "forward", "visit", "forward", "back"]
    args = [["home"], ["a"], ["b"], [1], [1], ["c"], [5], [9]]
    assert m.solve(ops, args) == [None, None, None, "a", "b", None, "c", "home"]


def test_visit_discards_forward_pages(load):
    m = load(NAME)
    ops = ["BrowserHistory", "visit", "visit", "visit", "back", "back", "visit", "forward"]
    args = [["x"], ["y"], ["z"], ["w"], [2], [1], ["q"], [3]]
    expected = [None, None, None, None, "y", "x", None, "q"]
    assert m.solve(ops, args) == expected
    assert m.minimal(ops, args) == expected
    assert m.brute_force(ops, args) == expected


def test_clamping(load):
    m = load(NAME)
    ops, args = ["BrowserHistory", "back", "forward", "visit", "visit"], [["h"], [5], [5], ["h"], ["h"]]
    assert m.solve(ops, args) == [None, "h", "h", None, None]
    ops, args = ops + ["back", "back"], args + [[1], [7]]
    assert m.solve(ops, args)[-2:] == ["h", "h"]


def test_random_against_model(load):
    m = load(NAME)
    rng = random.Random(133)
    for _ in range(300):
        ops, args = ["BrowserHistory"], [["p0"]]
        for i in range(rng.randint(0, 40)):
            op = rng.choice(["visit", "back", "forward"])
            ops.append(op)
            args.append([f"p{i + 1}"] if op == "visit" else [rng.randint(1, 4)])
        expected = model_run(ops, args)
        assert m.solve(ops, args) == expected
        assert m.minimal(ops, args) == expected
        assert m.brute_force(ops, args) == expected
