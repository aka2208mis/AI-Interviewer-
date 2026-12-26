from backend.services.auth import hash_password, normalize_email, verify_password


def test_password_hash_verifies_only_matching_password():
    stored = hash_password("correct horse battery staple")
    assert stored != "correct horse battery staple"
    assert verify_password("correct horse battery staple", stored)
    assert not verify_password("different password", stored)


def test_malformed_password_hash_is_rejected():
    assert not verify_password("anything", "not-a-valid-hash")


def test_email_normalization():
    assert normalize_email("  Person@Example.COM  ") == "person@example.com"
