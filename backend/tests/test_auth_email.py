"""Email addresses must be treated case-insensitively."""


def _register(client, email):
    return client.post(
        "/api/auth/register",
        json={"full_name": "Case Test", "email": email, "password": "casepass123"},
    )


def test_login_works_with_a_different_email_case(client):
    assert _register(client, "Mixed.Case@Example.com").status_code == 201
    res = client.post("/api/auth/login", json={"email": "mixed.case@example.com", "password": "casepass123"})
    assert res.status_code == 200
    res = client.post("/api/auth/login", json={"email": "MIXED.CASE@EXAMPLE.COM", "password": "casepass123"})
    assert res.status_code == 200


def test_emails_are_stored_lowercase(client):
    res = _register(client, "Stored.Lower@Example.com")
    assert res.json()["user"]["email"] == "stored.lower@example.com"


def test_cannot_register_the_same_email_in_a_different_case(client):
    assert _register(client, "dupe@example.com").status_code == 201
    assert _register(client, "DUPE@example.com").status_code == 409


def test_forgot_password_finds_the_account_regardless_of_case(client):
    _register(client, "forgot.case@example.com")
    res = client.post("/api/auth/forgot-password", json={"email": "Forgot.Case@Example.com"})
    assert res.status_code == 200
    assert res.json()["debug_reset_token"]  # an account was found, so a token was issued
