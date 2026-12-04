import pytest


@pytest.mark.parametrize("n", [20, 30, 45, 60, 75, 90, 120])
def test_phases_sum_exactly(load, n):
    plan = load("ex04_interview_day_checklist").phase_plan(n)
    assert sum(plan.values()) == n
    assert list(plan) == ["intro", "clarify+examples", "brute+optimise", "code", "test", "closing"]
    assert plan["intro"] == plan["closing"] == 5


@pytest.mark.parametrize("n, expected", [
    # same splits as the Chapter 2 timebox planner (section 2.7)
    (45, [5, 5, 9, 14, 7, 5]),
    (60, [5, 8, 12, 20, 10, 5]),
    (20, [5, 2, 2, 4, 2, 5]),   # 10 working min: 1.5/2.5/4/2 -> tie on .5 goes to the earlier phase
    (90, [5, 12, 20, 32, 16, 5]),
])
def test_phase_values(load, n, expected):
    assert list(load("ex04_interview_day_checklist").phase_plan(n).values()) == expected


@pytest.mark.parametrize("n", [10, 19, 121])
def test_phase_invalid(load, n):
    with pytest.raises(ValueError):
        load("ex04_interview_day_checklist").phase_plan(n)


def test_checklist_dates(load):
    m = load("ex04_interview_day_checklist")
    rows = m.checklist("2026-12-03 10:00", "virtual")
    assert rows[0] == ("Thu 2026-11-19 10:00", "T-14d",
                       "Start weak-area repair: top 3 areas from the readiness scorer")
    assert rows[-1][0] == "Fri 2026-12-04 10:00" and rows[-1][1] == "T+24h"
    whens = [r[0][4:] for r in rows]
    assert whens == sorted(whens)
    assert any("camera" in r[2] for r in rows)
    # tie at T-24h: the common item stays before the format item (stable sort)
    t24 = [r[2] for r in rows if r[1] == "T-24h"]
    assert t24[0].startswith("Light review") and "camera" in t24[1]


def test_checklist_crosses_month_and_year(load):
    rows = load("ex04_interview_day_checklist").checklist("2027-01-04 09:00", "virtual")
    assert rows[0][:2] == ("Mon 2026-12-21 09:00", "T-14d")


@pytest.mark.parametrize("delta, label", [
    ({"days": -14}, "T-14d"), ({"hours": -48}, "T-48h"), ({"minutes": -30}, "T-30m"),
    ({"hours": 1}, "T+1h"), ({"hours": 24}, "T+24h"), ({"minutes": -90}, "T-90m"),
])
def test_relative(load, delta, label):
    from datetime import timedelta
    assert load("ex04_interview_day_checklist").relative(timedelta(**delta)) == label


def test_onsite_and_bad_format(load):
    m = load("ex04_interview_day_checklist")
    rows = m.checklist("2026-12-10 13:30", "onsite")
    assert ("Thu 2026-12-10 13:15", "T-15m", "Arrive 15 minutes early; check in at reception") in rows
    assert not any("camera" in r[2] for r in rows)
    with pytest.raises(ValueError):
        m.checklist("2026-12-10 13:30", "phone")


def test_schedule_clock(load):
    sched = load("ex04_interview_day_checklist").phase_schedule("2026-12-03 10:00", 60)
    assert sched[3] == ("10:25", "10:45", "code", 20)
    assert sched[-1][1] == "11:00"
    assert all(a[1] == b[0] for a, b in zip(sched, sched[1:]))  # no gaps between phases


def test_last_mock_and_sleep_match_manuscript(load):
    # §48.1 puts the last full mock on day 10 of the 14-day repair (T-5d); §48.2 says usual bedtime
    rows = load("ex04_interview_day_checklist").checklist("2026-12-03 10:00", "virtual")
    mock = [r for r in rows if r[2].startswith("Last full mock")]
    assert mock == [("Sat 2026-11-28 10:00", "T-5d",
                     "Last full mock under real timing; score it with the rubric")]
    assert not any("sleep early" in r[2] for r in rows)
    assert any("sleep at your usual time" in r[2] for r in rows)
