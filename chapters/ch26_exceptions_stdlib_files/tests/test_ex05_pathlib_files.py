import pytest


@pytest.mark.parametrize("text, expected", [
    ("", {"chars": 0, "utf-8": 0, "utf-16": 2, "latin-1": 0}),        # utf-16 BOM only
    ("hello", {"chars": 5, "utf-8": 5, "utf-16": 12, "latin-1": 5}),
    ("café", {"chars": 4, "utf-8": 5, "utf-16": 10, "latin-1": 4}),
    ("日本", {"chars": 2, "utf-8": 6, "utf-16": 6, "latin-1": None}),
    ("😀", {"chars": 1, "utf-8": 4, "utf-16": 6, "latin-1": None}),   # surrogate pair
])
def test_byte_lengths(load, text, expected):
    assert load("ex05_pathlib_files").byte_lengths(text) == expected


def test_build_tree(load, tmp_path):
    m = load("ex05_pathlib_files")
    tree = m.build_tree(tmp_path, {"b/c/d.txt": "x", "a.txt": "y", "b/e.md": "z"})
    assert tree == ["a.txt", "b/c/d.txt", "b/e.md"]
    assert (tmp_path / "b" / "c" / "d.txt").read_text(encoding="utf-8") == "x"
    assert m.build_tree(tmp_path, {}) == tree                    # existing files still listed
    assert m.build_tree(tmp_path, {"a.txt": "new"}) == tree      # overwrite, no duplicate
    assert (tmp_path / "a.txt").read_text(encoding="utf-8") == "new"


@pytest.mark.parametrize("content, lines", [
    ("", 0), ("one", 1), ("one\n", 1), ("a\nb\nc\n", 3), ("a\n\nb", 3), ("\n\n", 2),
])
def test_count_lines(load, tmp_path, content, lines):
    m = load("ex05_pathlib_files")
    path = tmp_path / "f.txt"
    path.write_text(content, encoding="utf-8", newline="")
    assert m.count_lines(path) == lines
    assert m.count_lines_read(path) == lines


def test_naive_count_is_off_by_one(load, tmp_path):
    m = load("ex05_pathlib_files")
    path = tmp_path / "f.txt"
    path.write_text("a\nb\n", encoding="utf-8")
    assert m.count_lines_naive(path) == 3 and m.count_lines(path) == 2


def test_read_text_fallback(load, tmp_path):
    m = load("ex05_pathlib_files")
    legacy, modern, empty = tmp_path / "l.txt", tmp_path / "m.txt", tmp_path / "e.txt"
    legacy.write_bytes("café".encode("latin-1"))
    modern.write_bytes("café €".encode("utf-8"))
    empty.write_bytes(b"")
    assert m.read_text_fallback(legacy) == ("café", "latin-1")
    assert m.read_text_fallback(modern) == ("café €", "utf-8")
    assert m.read_text_fallback(empty) == ("", "utf-8")
    with pytest.raises(FileNotFoundError):
        m.read_text_fallback(tmp_path / "missing.txt")


def test_atomic_write_text(load, tmp_path):
    m = load("ex05_pathlib_files")
    target = tmp_path / "config.json"
    m.atomic_write_text(target, "v1")
    m.atomic_write_text(target, "v2 ünïcode")
    assert target.read_text(encoding="utf-8") == "v2 ünïcode"
    assert [p.name for p in tmp_path.iterdir()] == ["config.json"]    # no temp files left


def test_atomic_write_failure_keeps_old_file(load, tmp_path):
    m = load("ex05_pathlib_files")
    target = tmp_path / "data.txt"
    target.write_text("old", encoding="utf-8")
    with pytest.raises(UnicodeEncodeError):
        m.atomic_write_text(target, "bad \udcff surrogate")              # cannot encode
    assert target.read_text(encoding="utf-8") == "old"
    assert [p.name for p in tmp_path.iterdir()] == ["data.txt"]
