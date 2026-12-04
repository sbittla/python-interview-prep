import csv
import json
from datetime import date
from decimal import Decimal

import pytest

HEADER = "order_id,customer,item,quantity,unit_price,order_date\n"


def write(tmp_path, body):
    path = tmp_path / "orders.csv"
    path.write_text(HEADER + body, encoding="utf-8", newline="")
    return path


def test_load_sample_file(load):
    m = load("ex06_csv_json")
    orders, bad = m.load_orders(m.DATA)
    assert len(orders) == 5
    assert bad == [(5, "quantity: invalid value 'two'")]
    first = orders[0]
    assert first["item"] == "Widget, large"                 # quoted comma kept
    assert first["unit_price"] == Decimal("19.99") and first["order_date"] == date(2026, 1, 5)
    assert type(first["order_id"]) is int and type(first["quantity"]) is int


def test_naive_split_breaks_on_quotes(load):
    m = load("ex06_csv_json")
    line = '1001,Acme Corp,"Widget, large",3,19.99,2026-01-05'
    assert len(m.split_naive(line)) == 7
    assert len(next(csv.reader([line]))) == 6


@pytest.mark.parametrize("row, reason", [
    ("1,A,x,1,abc,2026-01-01\n", "unit_price: invalid value 'abc'"),     # InvalidOperation
    ("1,A,x,1,1.00,2026-13-01\n", "order_date: invalid value '2026-13-01'"),
    ("x1,A,x,1,1.00,2026-01-01\n", "order_id: invalid value 'x1'"),
    ("1,A,x\n", "quantity: invalid value None"),                      # short row -> None
])
def test_bad_rows_collected_not_raised(load, tmp_path, row, reason):
    m = load("ex06_csv_json")
    orders, bad = m.load_orders(write(tmp_path, "2,B,y,2,3.50,2026-02-02\n" + row))
    assert len(orders) == 1 and bad == [(3, reason)]


def test_header_only_and_multiline_field(load, tmp_path):
    m = load("ex06_csv_json")
    assert m.load_orders(write(tmp_path, "")) == ([], [])
    orders, bad = m.load_orders(write(tmp_path, '1,A,"two\nlines",1,1.00,2026-01-01\nz,B,y,1,1,2026-01-01\n'))
    assert orders[0]["item"] == "two\nlines"
    assert bad == [(4, "order_id: invalid value 'z'")]     # physical line, after the 2-line row


def test_revenue_by_customer_exact(load):
    m = load("ex06_csv_json")
    orders = [
        {"customer": "b", "quantity": 3, "unit_price": Decimal("0.10")},
        {"customer": "a", "quantity": 1, "unit_price": Decimal("0.20")},
        {"customer": "b", "quantity": 1, "unit_price": Decimal("0.00")},
    ]
    totals = m.revenue_by_customer(orders)
    assert list(totals) == ["a", "b"]
    assert totals == {"a": Decimal("0.20"), "b": Decimal("0.30")}
    assert m.revenue_by_customer([]) == {}


def test_revenue_on_sample(load):
    m = load("ex06_csv_json")
    totals = m.revenue_by_customer(m.load_orders(m.DATA)[0])
    assert totals == {"Acme Corp": Decimal("158.97"), "Globex": Decimal("84.98"),
                      "Umbrella": Decimal("15.50")}


def test_to_json(load):
    m = load("ex06_csv_json")
    text = m.to_json({"b": Decimal("1.50"), "a": date(2026, 1, 2), "c": [1, (2, 3)]})
    assert json.loads(text) == {"a": "2026-01-02", "b": "1.50", "c": [1, [2, 3]]}
    assert text.index('"a"') < text.index('"b"') and '\n  "a"' in text
    with pytest.raises(TypeError, match="set"):
        m.to_json({"s": {1, 2}})


def test_write_csv_roundtrip(load, tmp_path):
    m = load("ex06_csv_json")
    out = tmp_path / "r.csv"
    m.write_csv(out, [{"name": "Widget, large", "n": 1}, {"name": 'say "hi"', "n": 2}])
    with open(out, encoding="utf-8", newline="") as fh:
        assert list(csv.DictReader(fh)) == [{"name": "Widget, large", "n": "1"},
                                            {"name": 'say "hi"', "n": "2"}]
    assert b"\r\n\r\n" not in out.read_bytes()            # newline="" avoids blank lines on Windows


def test_write_csv_empty(load, tmp_path):
    m = load("ex06_csv_json")
    with pytest.raises(ValueError):
        m.write_csv(tmp_path / "e.csv", [])
    m.write_csv(tmp_path / "e.csv", [], fieldnames=["a", "b"])
    assert (tmp_path / "e.csv").read_text(encoding="utf-8").splitlines() == ["a,b"]
