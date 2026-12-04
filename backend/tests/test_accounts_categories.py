def test_account_crud(client, new_user):
    h = new_user()
    r = client.post("/accounts", json={"name": "Main bank", "type": "bank"}, headers=h)
    assert r.status_code == 201
    account_id = r.json()["id"]

    r = client.get("/accounts", headers=h)
    assert [a["id"] for a in r.json()] == [account_id]

    r = client.patch(f"/accounts/{account_id}", json={"name": "Renamed"}, headers=h)
    assert r.status_code == 200
    assert r.json()["name"] == "Renamed"
    assert r.json()["type"] == "bank"

    assert client.delete(f"/accounts/{account_id}", headers=h).status_code == 204
    assert client.get(f"/accounts/{account_id}", headers=h).status_code == 404


def test_cannot_touch_other_users_account(client, new_user):
    owner, intruder = new_user(), new_user()
    account_id = client.post("/accounts", json={"name": "Mine", "type": "cash"}, headers=owner).json()["id"]

    assert client.get(f"/accounts/{account_id}", headers=intruder).status_code == 404
    assert client.patch(f"/accounts/{account_id}", json={"name": "x"}, headers=intruder).status_code == 404
    assert client.delete(f"/accounts/{account_id}", headers=intruder).status_code == 404
    assert client.get("/accounts", headers=intruder).json() == []


def test_endpoints_require_login(client):
    assert client.get("/accounts").status_code == 401
    assert client.get("/categories").status_code == 401
    assert client.get("/transactions").status_code == 401


def test_category_duplicate_and_delete_rules(client, new_user):
    h = new_user()
    r = client.post("/categories", json={"name": "Food", "type": "expense"}, headers=h)
    assert r.status_code == 201
    category_id = r.json()["id"]

    # same name + type is a duplicate; same name with the other type is fine
    assert client.post("/categories", json={"name": "Food", "type": "expense"}, headers=h).status_code == 409
    assert client.post("/categories", json={"name": "Food", "type": "income"}, headers=h).status_code == 201

    account_id = client.post("/accounts", json={"name": "Cash", "type": "cash"}, headers=h).json()["id"]
    t = client.post(
        "/transactions",
        json={"account_id": account_id, "category_id": category_id, "amount": "5.00", "date": "2026-01-01"},
        headers=h,
    ).json()

    # a category that has transactions can't be deleted
    assert client.delete(f"/categories/{category_id}", headers=h).status_code == 409
    client.delete(f"/transactions/{t['id']}", headers=h)
    assert client.delete(f"/categories/{category_id}", headers=h).status_code == 204
