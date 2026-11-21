def test_register_and_login(client):
    register_response = client.post(
        "/auth/register",
        json={"email": "subesh@test.com", "password": "password123"}
    )
    assert register_response.status_code == 201
    assert register_response.json()["email"] == "subesh@test.com"

    login_response = client.post(
        "/auth/login",
        data={"username": "subesh@test.com", "password": "password123"},
    )
    assert login_response.status_code == 200
    assert "access_token" in login_response.json()


def test_shorten(client):
    client.post(
        "/auth/register",
        json={"email": "subesh@test.com", "password": "password123"},
    )
    response = client.post(
        "/auth/login",
        data={"username": "subesh@test.com", "password": "password123"},
    )
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    shorten_res = client.post(
        "/shorten",
        json={"original_url": "https://example.com"},
        headers=headers,
    )
    assert shorten_res.status_code in (200, 201)
    data = shorten_res.json()
    assert "short_code" in data
    assert len(data["short_code"]) > 0

    bad_res = client.post(
        "/shorten",
        json={"target_url": "not-a-valid-url"},
        headers=headers,
    )
    assert bad_res.status_code == 422

def test_shorten_without_token(client):
    res = client.post("/shorten", json={"target_url": "https://example.com"})
    assert res.status_code == 401

def test_redirect(client):
    client.post(
        "/auth/register",
        json={"email": "subesh@test.com", "password": "password123"},
    )
    login_res = client.post(
        "/auth/login",
        data={"username": "subesh@test.com", "password": "password123"},
    )
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    shorten_res = client.post(
        "/shorten",
        json={"original_url": "https://example.com"},
        headers=headers,
    )
    short_code = shorten_res.json()["short_code"]

    redirect_res = client.get(f"/{short_code}", follow_redirects=False)
    assert redirect_res.status_code in (307, 302)
    assert redirect_res.headers["location"].startswith("https://example.com")