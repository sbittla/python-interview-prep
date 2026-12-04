import pytest

M = "ex12_review_this_pr"


def test_fixed_function_on_data(load):
    m = load(M)
    assert m.top_spenders(m.DATA, 3) == ([("cho", 55.0), ("ben", 52.5), ("ana", 50.0)], [5])


@pytest.mark.parametrize("n, names", [(0, []), (1, ["cho"]), (10, ["cho", "ben", "ana", "eli"])])
def test_n_bounds(load, n, names):
    m = load(M)
    assert [c for c, _ in m.top_spenders(m.DATA, n)[0]] == names


def test_negative_n(load):
    m = load(M)
    with pytest.raises(ValueError):
        m.top_spenders(m.DATA, -1)


def test_ties_break_by_name_and_bad_rows_reported(load, tmp_path):
    m = load(M)
    p = tmp_path / "o.csv"
    p.write_text("customer,amount\nzed,10\namy,10\nbob\n,\nkim,1e1\n", encoding="utf-8")
    top, skipped = m.top_spenders(p, 3)
    assert top == [("amy", 10.0), ("kim", 10.0), ("zed", 10.0)]
    assert skipped == [3, 4]


def test_header_only_file(load, tmp_path):
    m = load(M)
    p = tmp_path / "o.csv"
    p.write_text("customer,amount\n", encoding="utf-8")
    assert m.top_spenders(p, 3) == ([], [])


def test_pr_is_actually_broken(load):
    m = load(M)
    outcome, leaked = m.run_pr(m.DATA, 3)
    assert outcome.startswith("TypeError") and leaked == 1


def test_review_finds_every_planted_defect(load):
    m = load(M)
    found, missed = m.score_review(m.REVIEW)
    assert missed == [] and len(found) == len(m.PLANTED)
    assert m.score_review([]) == ([], list(m.PLANTED))
    assert m.score_review([c for c in m.REVIEW if c.severity == "nit"])[0] == []


def test_review_comments_are_labelled_and_actionable(load):
    m = load(M)
    severities = {"blocking", "should-fix", "nit", "question"}
    categories = {"correctness", "complexity", "readability", "safety"}
    for c in m.REVIEW:
        assert c.severity in severities and c.category in categories
        assert "Suggestion" in c.text or "?" in c.text
        assert not any(w in c.text.lower() for w in ("obviously", "stupid", "you forgot"))
    assert sum(c.severity == "blocking" for c in m.REVIEW) >= 3
