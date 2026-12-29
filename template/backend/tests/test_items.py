import pytest
from sqlalchemy import text


def test_create_get_list_delete(client, base, auth):
    headers = auth(auth.READ, auth.WRITE)

    created = client.post(f"{base}/items", json={"name": "First"}, headers=headers)
    assert created.status_code == 201
    item = created.json()
    assert set(item) == {"id", "name", "createdAt"}
    assert item["createdAt"].endswith("Z") or item["createdAt"].endswith("+00:00")

    assert client.get(f"{base}/items/{item['id']}", headers=headers).json() == item
    page = client.get(f"{base}/items", headers=headers).json()
    assert page == {"items": [item], "nextCursor": None}

    assert client.delete(f"{base}/items/{item['id']}", headers=headers).status_code == 204
    assert client.get(f"{base}/items/{item['id']}", headers=headers).status_code == 404


def test_cursor_pagination(client, base, auth):
    headers = auth(auth.READ, auth.WRITE)
    ids = [
        client.post(f"{base}/items", json={"name": f"n{i}"}, headers=headers).json()["id"]
        for i in range(5)
    ]

    seen, cursor = [], None
    while True:
        params = {"limit": 2, **({"cursor": cursor} if cursor else {})}
        page = client.get(f"{base}/items", params=params, headers=headers).json()
        seen += [item["id"] for item in page["items"]]
        cursor = page["nextCursor"]
        if cursor is None:
            break
    assert seen == ids


def test_requires_token(client, base):
    response = client.get(f"{base}/items")
    assert response.status_code == 401
    assert response.headers["content-type"] == "application/problem+json"


def test_requires_scope(client, base, auth):
    response = client.post(f"{base}/items", json={"name": "x"}, headers=auth(auth.READ))
    assert response.status_code == 403
    assert response.json()["requiredScopes"] == [auth.WRITE]


def test_not_found_is_problem(client, base, auth):
    response = client.get(f"{base}/items/01ARZ3NDEKTSV4RRFFQ69G5FAV", headers=auth(auth.READ))
    assert response.status_code == 404
    assert response.json()["type"] == "https://necsora.com/problems/not-found"


def test_validation_error_is_problem(client, base, auth):
    response = client.post(f"{base}/items", json={"name": ""}, headers=auth(auth.WRITE))
    assert response.status_code == 422
    assert response.json()["errors"][0]["location"] == "body.name"


def test_customers_are_isolated(client, base, auth, multi_tenant):
    if not multi_tenant:
        pytest.skip("single-tenant component")
    customer_a = auth(auth.READ, auth.WRITE, customer="customer-a")
    customer_b = auth(auth.READ, auth.WRITE, customer="customer-b")

    item = client.post(f"{base}/items", json={"name": "Private"}, headers=customer_a).json()

    # the same application tenant under another customer is an unrelated tenant
    assert client.get(f"{base}/items/{item['id']}", headers=customer_b).status_code == 404
    assert client.get(f"{base}/items", headers=customer_b).json()["items"] == []
    assert client.delete(f"{base}/items/{item['id']}", headers=customer_b).status_code == 404


def test_application_tenants_are_isolated(client, auth, multi_tenant):
    if not multi_tenant:
        pytest.skip("single-tenant component")
    headers = auth(auth.READ, auth.WRITE)
    one, two = "/v1/tenants/tenant-one", "/v1/tenants/tenant-two"

    item = client.post(f"{one}/items", json={"name": "Private"}, headers=headers).json()

    assert client.get(f"{one}/items/{item['id']}", headers=headers).status_code == 200
    assert client.get(f"{two}/items/{item['id']}", headers=headers).status_code == 404
    assert client.get(f"{two}/items", headers=headers).json()["items"] == []


def test_token_without_customer_tenant_is_rejected(client, base, issuer, auth, multi_tenant):
    if not multi_tenant:
        pytest.skip("single-tenant component")
    headers = issuer.headers(scopes=[auth.READ], customer=None)
    assert client.get(f"{base}/items", headers=headers).status_code == 403


def test_invalid_tenant_id_is_rejected(client, auth, multi_tenant):
    if not multi_tenant:
        pytest.skip("single-tenant component")
    response = client.get("/v1/tenants/-bad/items", headers=auth(auth.READ))
    assert response.status_code == 422


def test_a_value_the_database_cannot_store_is_a_validation_error(client, base, auth):
    response = client.post(f"{base}/items", json={"name": "a\x00b"}, headers=auth(auth.WRITE))
    assert response.status_code == 422


def test_rows_record_who_wrote_them(client, base, auth):
    client.post(f"{base}/items", json={"name": "Mine"}, headers=auth(auth.WRITE))
    with client.app.state.engine.connect() as connection:
        connection.execute(text(f"SET search_path TO {client.app.state.schema}"))
        row = connection.execute(text("SELECT created_by, updated_by FROM items")).one()
    assert row.created_by and row.created_by == row.updated_by
