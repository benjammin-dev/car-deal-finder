def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_create_and_get_listing(client, listing_payload):
    created = client.post("/listings", json=listing_payload)
    assert created.status_code == 200
    listing_id = created.json()["id"]

    detail = client.get(f"/listings/{listing_id}").json()
    assert detail["model"] == "RAV4"
    assert [p["price"] for p in detail["price_history"]] == [17000]


def test_get_missing_listing_returns_404(client):
    assert client.get("/listings/999").status_code == 404


def test_invalid_listing_is_rejected(client, listing_payload):
    listing_payload["price"] = -5
    assert client.post("/listings", json=listing_payload).status_code == 422


def test_filters(client, listing_payload):
    client.post("/listings", json=listing_payload)
    client.post(
        "/listings",
        json={**listing_payload, "source_id": "t-2", "make": "Honda", "model": "CR-V",
              "price": 12000, "mileage": 120000},
    )

    assert len(client.get("/listings", params={"make": "honda"}).json()) == 1
    assert len(client.get("/listings", params={"max_price": 15000}).json()) == 1
    assert len(client.get("/listings", params={"max_mileage": 100000}).json()) == 1
    prices = [item["price"] for item in client.get("/listings").json()]
    assert prices == sorted(prices)
