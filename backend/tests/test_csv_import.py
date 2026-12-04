from tests.helpers import setup_basics

GOOD_CSV = """date,type,category,amount,note
2026-03-01,expense,Groceries,45.20,weekly shop
2026-03-02,income,Salary,"2,500.00",
"""


def _upload(client, headers, account_id, text):
    return client.post(
        "/transactions/import",
        data={"account_id": str(account_id)},
        files={"file": ("transactions.csv", text.encode(), "text/csv")},
        headers=headers,
    )


def _account(client, headers):
    return client.post("/accounts", json={"name": "Bank", "type": "bank"}, headers=headers).json()["id"]


def test_import_valid_csv(client, new_user):
    h = new_user()
    account_id = _account(client, h)

    r = _upload(client, h, account_id, GOOD_CSV)
    assert r.status_code == 201, r.text
    assert r.json() == {"imported": 2, "categories_created": 2}

    assert client.get("/transactions", headers=h).json()["total"] == 2
    names = {c["name"] for c in client.get("/categories", headers=h).json()}
    assert names == {"Groceries", "Salary"}

    # importing again reuses the categories instead of creating new ones
    r = _upload(client, h, account_id, GOOD_CSV)
    assert r.json() == {"imported": 2, "categories_created": 0}


def test_import_matches_existing_category_case_insensitively(client, new_user):
    h = new_user()
    account_id, _ = setup_basics(client, h)  # already has an expense category called "Food"

    r = _upload(client, h, account_id, "date,type,category,amount\n2026-03-01,expense,food,9.99\n")
    assert r.status_code == 201, r.text
    assert r.json()["categories_created"] == 0


def test_invalid_rows_import_nothing(client, new_user):
    h = new_user()
    account_id = _account(client, h)
    bad = (
        "date,type,category,amount\n"
        "2026-03-01,expense,Food,10.00\n"   # row 2: fine
        "03/04/2026,expense,Food,10.00\n"   # row 3: bad date
        "2026-03-05,spend,Food,10.00\n"     # row 4: bad type
        "2026-03-06,expense,Food,-5\n"      # row 5: negative amount
    )
    r = _upload(client, h, account_id, bad)
    assert r.status_code == 422
    errors = r.json()["detail"]["errors"]
    assert [e["row"] for e in errors] == [3, 4, 5]

    # all-or-nothing: the valid first row was not saved either
    assert client.get("/transactions", headers=h).json()["total"] == 0
    assert client.get("/categories", headers=h).json() == []


def test_missing_columns_rejected(client, new_user):
    h = new_user()
    account_id = _account(client, h)
    r = _upload(client, h, account_id, "date,amount\n2026-03-01,10.00\n")
    assert r.status_code == 422
    assert "type" in r.json()["detail"]


def test_cannot_import_into_someone_elses_account(client, new_user):
    owner, intruder = new_user(), new_user()
    account_id = _account(client, owner)
    assert _upload(client, intruder, account_id, GOOD_CSV).status_code == 404
