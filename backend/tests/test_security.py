"""Password hashing must work with the installed bcrypt, including edge cases
that used to make account creation crash with a server error."""
from app.security import hash_password, verify_password


def test_hash_and_verify_roundtrip():
    hashed = hash_password("correct-horse1")
    assert hashed != "correct-horse1"
    assert verify_password("correct-horse1", hashed)
    assert not verify_password("wrong-password1", hashed)


def test_long_password_over_72_bytes_does_not_crash():
    long_password = "a1" * 60  # 120 bytes
    hashed = hash_password(long_password)
    assert verify_password(long_password, hashed)


def test_unicode_password_is_supported():
    hashed = hash_password("pässwörd-日本語1")
    assert verify_password("pässwörd-日本語1", hashed)


def test_verify_returns_false_for_a_malformed_hash():
    assert verify_password("anything1", "not-a-bcrypt-hash") is False


def test_register_with_a_very_long_password_succeeds(client):
    res = client.post(
        "/api/auth/register",
        json={"full_name": "Long Pass", "email": "long.pass@example.com", "password": "x9" * 60},
    )
    assert res.status_code == 201
