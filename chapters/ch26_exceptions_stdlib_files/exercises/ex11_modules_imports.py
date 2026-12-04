"""
Exercise 11 — Modules, packages and ``__name__ == "__main__"``  [Tier: ★ Core]
Chapter 26 · Pattern: how imports find, run and cache code · Target time: 20 min

Problem
-------
Build a throw-away package inside a ``tempfile.TemporaryDirectory()`` and observe the import
system without touching the real ``sys.path`` permanently:

1. ``write_files(root, files)`` writes a dict ``{"relative/path.py": source}`` under ``root``.
2. ``on_path(root)`` is a context manager that puts ``root`` first on ``sys.path`` and, on exit,
   removes it again *and* forgets every module imported from under ``root`` (so repeated demos and
   tests start fresh).
3. ``import_log(root, dotted, times)`` imports ``dotted`` ``times`` times with
   ``importlib.import_module`` and returns the list of module bodies that actually ran, in order
   (the package files append to a ``RUNS`` list that ``on_path`` puts on ``builtins``).
4. ``name_when(root, relpath, how)`` returns the value of ``__name__`` inside a module when it is
   ``"imported"``, ``"run as script"`` (``runpy.run_path``, like ``python file.py``) or
   ``"run with -m"`` (``runpy.run_module``, like ``python -m pkg.mod``).
5. ``try_import(root, dotted)`` returns ``"ok"`` or ``"<ExcType>: <message>"`` so the demo can show
   the circular-import and relative-import failures.

Examples
--------
>>> with tempfile.TemporaryDirectory() as tmp:
...     write_files(tmp, {"shop/__init__.py": "", "shop/cart.py": "X = 1"})
...     name_when(tmp, "shop/cart.py", "imported")
'shop.cart'

Constraints
-----------
- Never leave ``root`` on ``sys.path`` or its modules in ``sys.modules`` after a helper returns.
- Call ``importlib.invalidate_caches()`` after creating files at run time; the path finders cache
  directory listings.

Hints
-----
- ``importlib.import_module`` returns the cached module from ``sys.modules`` on a second call.
- ``runpy.run_path(path, run_name="__main__")`` executes a file as a script and returns its globals.
- A relative import (``from . import x``) needs ``__package__``; a file run as a script has none.

Follow-ups
----------
- Why does a file called ``random.py`` in your project break ``import random`` elsewhere?
  (The script's folder is first on ``sys.path``, so it shadows the standard library module.)
- What is ``__init__.py`` for, now that namespace packages exist (3.3+)? (Package-level code and
  an explicit marker; without it you get a namespace package.)
- How do you break a circular import? (Move the shared code to a third module, import the module
  instead of a name, or import inside the function.)
"""
from __future__ import annotations

import builtins
import importlib
import re
import runpy
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

PACKAGE = {
    "shop/__init__.py": 'RUNS.append("shop")\n',
    "shop/cart.py": (
        'RUNS.append("shop.cart")\n'
        "from . import pricing          # relative import: needs a parent package\n"
        "NAME = __name__\n"
        "def total(items):\n"
        "    return sum(pricing.price(i) for i in items)\n"
        'if __name__ == "__main__":\n'
        '    RUNS.append("cart main block")\n'
    ),
    "shop/pricing.py": "def price(item):\n    return {'tea': 3, 'milk': 2}[item]\n",
    "shop/report.py": (
        "NAME = __name__\n"
        'if __name__ == "__main__":\n'
        '    RUNS.append("report main block")\n'
    ),
    # a circular pair: a imports b, b imports a name from the half-initialised a
    "loop_a.py": "import loop_b\nVALUE = 1\n",
    "loop_b.py": "from loop_a import VALUE\n",
}


def write_files(root, files: dict[str, str]) -> None:
    for rel, source in files.items():
        target = Path(root) / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(source, encoding="utf-8")
    importlib.invalidate_caches()


@contextmanager
def on_path(root):
    raise NotImplementedError("TODO")


def import_log(root, dotted: str, times: int) -> list[str]:
    """Import ``dotted`` ``times`` times; return which module bodies ran, in order."""
    raise NotImplementedError("TODO")


def name_when(root, relpath: str, how: str) -> str:
    raise NotImplementedError("TODO")


def try_import(root, dotted: str) -> str:
    raise NotImplementedError("TODO")


def try_run_script(root, relpath: str) -> str:
    raise NotImplementedError("TODO")


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        write_files(tmp, PACKAGE)

        print("== a module body runs once per process ==")
        print("import shop.cart 3 times -> bodies run:", import_log(tmp, "shop.cart", 3))

        print("\n== __name__ depends on how the file is started ==")
        for how in ("imported", "run as script", "run with -m"):
            print(f"report.py {how:<13} -> __name__ = {name_when(tmp, 'shop/report.py', how)!r}")

        print("\n== relative import needs a package ==")
        print("python -m shop.cart  :", "ok" if name_when(tmp, "shop/cart.py", "run with -m")
              == "__main__" else "failed")
        print("python shop/cart.py  :", try_run_script(tmp, "shop/cart.py"))

        print("\n== circular import ==")
        print("import loop_a:", try_import(tmp, "loop_a"))
        print("import loop_b:", try_import(tmp, "loop_b"), "(same files, other entry point)")

        print("\n== nothing leaked ==")
        print("tmp on sys.path:", str(Path(tmp).resolve()) in sys.path,
              "| shop in sys.modules:", "shop" in sys.modules)


if __name__ == "__main__":
    main()
