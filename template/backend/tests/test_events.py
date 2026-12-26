"""Events published through the outbox when items change."""

import json
import time
from pathlib import Path

import jsonschema
from sqlalchemy import select

EVENTS_DIR = Path(__file__).parent.parent.parent / "events"


def wait_until(condition, timeout=5.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if condition():
            return True
        time.sleep(0.05)
    return condition()


def published_events(client):
    return [json.loads(payload) for _, payload in client.app.state.bus.broker.published]


def outbox(client):
    tables = client.app.state.bus.tables
    with client.app.state.engine.connect() as connection:
        return connection.execute(select(tables.outbox)).mappings().all()


def test_create_and_delete_publish_events(client, base, auth):
    headers = {**auth(auth.READ, auth.WRITE, customer="customer-a"), "X-Correlation-Id": "corr-42"}
    item = client.post(f"{base}/items", json={"name": "Evented"}, headers=headers).json()
    client.delete(f"{base}/items/{item['id']}", headers=headers)

    assert wait_until(lambda: len(published_events(client)) == 2)
    created, deleted = published_events(client)
    component = client.app.state.component

    assert created["type"] == f"com.necsora.{component}.item.created"
    assert created["source"] == f"/{component}"
    assert created["subject"] == item["id"]
    assert created["data"] == {"itemId": item["id"], "name": "Evented"}
    assert created["correlationid"] == "corr-42"
    assert deleted["type"] == f"com.necsora.{component}.item.deleted"
    # the relay marks a row just after the broker has received it
    assert wait_until(lambda: all(row["published_at"] is not None for row in outbox(client)))


def test_both_tenants_are_carried_by_events(client, base, auth, multi_tenant):
    client.post(f"{base}/items", json={"name": "x"}, headers=auth(auth.WRITE, customer="cust-z"))
    assert wait_until(lambda: len(published_events(client)) == 1)
    event = published_events(client)[0]
    assert event.get("customerid") == ("cust-z" if multi_tenant else None)
    assert event.get("tenantid") == ("fit-point" if multi_tenant else None)


def test_event_data_matches_declared_schemas(client, base, auth):
    headers = auth(auth.READ, auth.WRITE)
    item = client.post(f"{base}/items", json={"name": "Schema"}, headers=headers).json()
    client.delete(f"{base}/items/{item['id']}", headers=headers)
    assert wait_until(lambda: len(published_events(client)) == 2)
    for event in published_events(client):
        name = event["type"].split(".", 3)[3]  # item.created
        schema = json.loads((EVENTS_DIR / f"{name}.json").read_text(encoding="utf-8"))
        jsonschema.validate(event["data"], schema)


def test_failed_request_publishes_nothing(client, base, auth):
    client.post(f"{base}/items", json={"name": ""}, headers=auth(auth.WRITE))  # 422
    client.delete(f"{base}/items/01ARZ3NDEKTSV4RRFFQ69G5FAV", headers=auth(auth.WRITE))  # 404
    assert outbox(client) == []
