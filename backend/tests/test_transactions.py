from decimal import Decimal


def _setup(client, headers):
    account_id = client.post("/accounts", json={"name": "Bank", "type": "bank"}, headers=headers).json()["id"]
    food = client.post("/categories", json={"name": "Food", "type": "expense"}, headers=headers).json()["id"]
    salary = client.post("/categories", json={"name": "Salary", "type": "income"}, headers=headers).json()["id"]
    return account_id, food, salary


def _add(client, headers, account_id, category_id, amount, date, note=None):
    r = client.post(
        "/transactions",
        json={"account_id": account_id, "category_id": category_id, "amount": amount, "date": date, "note": note},
        headers=headers,
    )
    assert r.status_code == 201, r.text
    return r.json()


def test_create_and_get_transaction(client, new_user):
    h = new_user()
    account_id, food, _ = _setup(client, h)
    t = _add(client, h, account_id, food, "12.50", "2026-02-10", "lunch")
    assert Decimal(t["amount"]) == Decimal("12.50")

    r = client.get(f"/transactions/{t['id']}", headers=h)
    assert r.status_code == 200
    assert r.json()["note"] == "lunch"


def test_amount_must_be_positive(client, new_user):
    h = new_user()
    account_id, food, _ = _setup(client, h)
    for bad in ("0", "-5.00"):
        r = client.post(
            "/transactions",
            json={"account_id": account_id, "category_id": food, "amount": bad, "date": "2026-02-10"},
            headers=h,
        )
        assert r.status_code == 422


def test_filters_and_pagination(client, new_user):
    h = new_user()
    account_id, food, salary = _setup(client, h)
    _add(client, h, account_id, food, "10.00", "2026-01-10")
    _add(client, h, account_id, food, "20.00", "2026-02-10")
    _add(client, h, account_id, salary, "1000.00", "2026-02-20")

    r = client.get("/transactions", headers=h)
    body = r.json()
    assert body["total"] == 3
    assert body["items"][0]["date"] == "2026-02-20"  # newest first

    r = client.get("/transactions", params={"date_from": "2026-02-01"}, headers=h)
    assert r.json()["total"] == 2

    r = client.get("/transactions", params={"date_to": "2026-01-31"}, headers=h)
    assert r.json()["total"] == 1

    r = client.get("/transactions", params={"category_id": salary}, headers=h)
    assert r.json()["total"] == 1

    r = client.get("/transactions", params={"limit": 1, "offset": 1}, headers=h)
    body = r.json()
    assert body["total"] == 3
    assert len(body["items"]) == 1
    assert body["items"][0]["date"] == "2026-02-10"


def test_update_and_delete_transaction(client, new_user):
    h = new_user()
    account_id, food, _ = _setup(client, h)
    t = _add(client, h, account_id, food, "10.00", "2026-02-10")

    r = client.patch(f"/transactions/{t['id']}", json={"amount": "15.25", "note": "updated"}, headers=h)
    assert r.status_code == 200
    assert Decimal(r.json()["amount"]) == Decimal("15.25")
    assert r.json()["note"] == "updated"

    r = client.patch(f"/transactions/{t['id']}", json={"amount": None}, headers=h)
    assert r.status_code == 422

    assert client.delete(f"/transactions/{t['id']}", headers=h).status_code == 204
    assert client.get(f"/transactions/{t['id']}", headers=h).status_code == 404


def test_users_are_isolated(client, new_user):
    owner, intruder = new_user(), new_user()
    account_id, food, _ = _setup(client, owner)
    t = _add(client, owner, account_id, food, "10.00", "2026-02-10")

    # the intruder can't read, edit, or delete it, and can't see it in lists
    assert client.get(f"/transactions/{t['id']}", headers=intruder).status_code == 404
    assert client.patch(f"/transactions/{t['id']}", json={"note": "x"}, headers=intruder).status_code == 404
    assert client.delete(f"/transactions/{t['id']}", headers=intruder).status_code == 404
    assert client.get("/transactions", headers=intruder).json()["total"] == 0

    # ...and can't attach their own transaction to the owner's account or category
    own_account, own_category, _ = _setup(client, intruder)
    r = client.post(
        "/transactions",
        json={"account_id": account_id, "category_id": own_category, "amount": "1.00", "date": "2026-02-10"},
        headers=intruder,
    )
    assert r.status_code == 404
    r = client.post(
        "/transactions",
        json={"account_id": own_account, "category_id": food, "amount": "1.00", "date": "2026-02-10"},
        headers=intruder,
    )
    assert r.status_code == 404
