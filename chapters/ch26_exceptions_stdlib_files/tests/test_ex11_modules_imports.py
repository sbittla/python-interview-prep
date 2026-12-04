import sys
from pathlib import Path

import pytest


@pytest.fixture
def pkg(load, tmp_path):
    m = load("ex11_modules_imports")
    m.write_files(tmp_path, m.PACKAGE)
    return m, tmp_path


def test_module_body_runs_once_parent_first(pkg):
    m, root = pkg
    assert m.import_log(root, "shop.cart", 3) == ["shop", "shop.cart"]
    assert m.import_log(root, "shop", 2) == ["shop"]
    assert m.import_log(root, "shop.cart", 0) == []


def test_fresh_after_each_block(pkg):
    m, root = pkg
    assert m.import_log(root, "shop.cart", 1) == ["shop", "shop.cart"]
    assert m.import_log(root, "shop.cart", 1) == ["shop", "shop.cart"]   # cache was cleared


@pytest.mark.parametrize("relpath, how, expected", [
    ("shop/report.py", "imported", "shop.report"),
    ("shop/report.py", "run as script", "__main__"),
    ("shop/report.py", "run with -m", "__main__"),
    ("shop/cart.py", "run with -m", "__main__"),
])
def test_name_when(pkg, relpath, how, expected):
    m, root = pkg
    assert m.name_when(root, relpath, how) == expected


def test_name_when_bad_mode(pkg):
    m, root = pkg
    with pytest.raises(ValueError):
        m.name_when(root, "shop/report.py", "exec")


def test_relative_import_needs_package(pkg):
    m, root = pkg
    assert m.try_run_script(root, "shop/cart.py") == \
        "ImportError: attempted relative import with no known parent package"
    assert m.try_run_script(root, "shop/report.py") == "ok"
    assert m.try_import(root, "shop.cart") == "ok"


def test_circular_import(pkg):
    m, root = pkg
    result = m.try_import(root, "loop_a")
    assert result.startswith("ImportError: cannot import name 'VALUE'")
    assert "circular import" in result and str(root) not in result
    # Starting from the other end works: loop_b -> loop_a runs fully (it only does
    # `import loop_b`, which finds the half-built module) -> VALUE exists. Order matters.
    assert m.try_import(root, "loop_b") == "ok"


def test_missing_module(pkg):
    m, root = pkg
    assert m.try_import(root, "shop.nope").startswith("ModuleNotFoundError: No module named")


def test_nothing_leaks(pkg):
    m, root = pkg
    before_path, before_mods = list(sys.path), set(sys.modules)
    m.import_log(root, "shop.cart", 1)
    m.try_import(root, "loop_a")
    m.name_when(root, "shop/report.py", "run with -m")
    assert sys.path == before_path
    assert not {"shop", "shop.cart", "loop_a", "loop_b"} & set(sys.modules)
    assert set(sys.modules) - before_mods == set()
    assert str(Path(root).resolve()) not in sys.path


def test_on_path_cleans_up_on_error(pkg):
    m, root = pkg
    with pytest.raises(RuntimeError, match="boom"):
        with m.on_path(root):
            __import__("shop")
            raise RuntimeError("boom")
    assert "shop" not in sys.modules and str(Path(root).resolve()) not in sys.path
