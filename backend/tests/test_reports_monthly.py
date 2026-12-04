from decimal import Decimal

from tests.helpers import add_transaction, setup_basics


def _seed(client, headers):
    account_id, c = setup_basics(client, headers)
    add_transaction(client, headers, account_id, c["salary"], "1000.00", "2026-01-05")
    add_transaction(client, headers, account_id, c["food"], "100.50", "2026-01-10")
    add_transaction(client, headers, account_id, c["food"], "50.00", "2026-01-20")
    add_transaction(client, headers, account_id, c["food"], "20.00", "2026-02-03")


def test_monthly_summary_totals(client, new_user):
    h = new_user()
    _seed(client, h)

    r = client.get("/reports/monthly-summary", headers=h)
    assert r.status_code == 200
    jan, feb = r.json()

    assert jan["month"] == "2026-01"
    assert Decimal(jan["income"]) == Decimal("1000.00")
    assert Decimal(jan["expenses"]) == Decimal("150.50")
    assert Decimal(jan["net"]) == Decimal("849.50")

    assert feb["month"] == "2026-02"
    assert Decimal(feb["income"]) == Decimal("0")
    assert Decimal(feb["expenses"]) == Decimal("20.00")
    assert Decimal(feb["net"]) == Decimal("-20.00")


def test_monthly_summary_date_filter(client, new_user):
    h = new_user()
    _seed(client, h)
    r = client.get("/reports/monthly-summary", params={"date_from": "2026-02-01"}, headers=h)
    assert [row["month"] for row in r.json()] == ["2026-02"]


def test_monthly_summary_rejects_backwards_range(client, new_user):
    h = new_user()
    r = client.get(
        "/reports/monthly-summary", params={"date_from": "2026-03-01", "date_to": "2026-01-01"}, headers=h
    )
    assert r.status_code == 422


def test_monthly_summary_only_counts_own_data(client, new_user):
    owner, other = new_user(), new_user()
    _seed(client, owner)
    assert client.get("/reports/monthly-summary", headers=other).json() == []


def test_reports_require_login(client):
    assert client.get("/reports/monthly-summary").status_code == 401
