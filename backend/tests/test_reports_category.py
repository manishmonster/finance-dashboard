from decimal import Decimal

from tests.helpers import add_transaction, setup_basics


def _seed(client, headers):
    account_id, c = setup_basics(client, headers)
    add_transaction(client, headers, account_id, c["salary"], "2000.00", "2026-01-05")
    add_transaction(client, headers, account_id, c["food"], "100.00", "2026-01-10")
    add_transaction(client, headers, account_id, c["food"], "50.00", "2026-02-10")
    add_transaction(client, headers, account_id, c["rent"], "850.00", "2026-01-01")
    return c


def test_by_category_defaults_to_expenses_biggest_first(client, new_user):
    h = new_user()
    _seed(client, h)

    r = client.get("/reports/by-category", headers=h)
    assert r.status_code == 200
    body = r.json()

    assert body["type"] == "expense"
    assert Decimal(body["total"]) == Decimal("1000.00")
    assert [row["category"] for row in body["rows"]] == ["Rent", "Food"]

    rent, food = body["rows"]
    assert Decimal(rent["total"]) == Decimal("850.00")
    assert Decimal(rent["percent"]) == Decimal("85.0")
    assert food["transactions"] == 2
    assert Decimal(food["percent"]) == Decimal("15.0")


def test_by_category_income(client, new_user):
    h = new_user()
    _seed(client, h)
    body = client.get("/reports/by-category", params={"type": "income"}, headers=h).json()
    assert [row["category"] for row in body["rows"]] == ["Salary"]
    assert Decimal(body["rows"][0]["percent"]) == Decimal("100.0")


def test_by_category_date_filter(client, new_user):
    h = new_user()
    _seed(client, h)
    body = client.get("/reports/by-category", params={"date_from": "2026-02-01"}, headers=h).json()
    assert [row["category"] for row in body["rows"]] == ["Food"]
    assert Decimal(body["total"]) == Decimal("50.00")


def test_by_category_empty_and_isolated(client, new_user):
    owner, other = new_user(), new_user()
    _seed(client, owner)
    body = client.get("/reports/by-category", headers=other).json()
    assert body["rows"] == []
    assert Decimal(body["total"]) == Decimal("0")
