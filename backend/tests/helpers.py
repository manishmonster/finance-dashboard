"""Small helpers shared by the report and import tests."""


def setup_basics(client, headers):
    """Create one account and a few categories. Returns (account_id, {name: category_id})."""
    account_id = client.post("/accounts", json={"name": "Bank", "type": "bank"}, headers=headers).json()["id"]
    categories = {}
    for key, name, kind in (
        ("food", "Food", "expense"),
        ("rent", "Rent", "expense"),
        ("salary", "Salary", "income"),
    ):
        r = client.post("/categories", json={"name": name, "type": kind}, headers=headers)
        assert r.status_code == 201, r.text
        categories[key] = r.json()["id"]
    return account_id, categories


def add_transaction(client, headers, account_id, category_id, amount, date):
    r = client.post(
        "/transactions",
        json={"account_id": account_id, "category_id": category_id, "amount": amount, "date": date},
        headers=headers,
    )
    assert r.status_code == 201, r.text
    return r.json()
