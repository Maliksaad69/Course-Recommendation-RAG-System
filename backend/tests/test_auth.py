def test_user_registration_login_and_profile(test_client):
    # 1. Register new user
    reg_payload = {
        "email": "student@nastp.edu.pk",
        "password": "SecurePassword123!",
        "full_name": "NASTP Student",
    }
    reg_res = test_client.post("/auth/register", json=reg_payload)
    assert reg_res.status_code == 200
    reg_data = reg_res.json()
    assert "access_token" in reg_data
    token = reg_data["access_token"]

    # 2. Duplicate registration fails
    dup_res = test_client.post("/auth/register", json=reg_payload)
    assert dup_res.status_code == 400

    # 3. Login with credentials
    login_payload = {
        "email": "student@nastp.edu.pk",
        "password": "SecurePassword123!",
    }
    login_res = test_client.post("/auth/login", json=login_payload)
    assert login_res.status_code == 200
    assert "access_token" in login_res.json()

    # 4. Login with invalid password fails
    bad_login_res = test_client.post(
        "/auth/login", json={"email": "student@nastp.edu.pk", "password": "WrongPassword"}
    )
    assert bad_login_res.status_code == 401

    # 5. Access protected /auth/me profile route with token
    headers = {"Authorization": f"Bearer {token}"}
    profile_res = test_client.get("/auth/me", headers=headers)
    assert profile_res.status_code == 200
    profile_data = profile_res.json()
    assert profile_data["email"] == "student@nastp.edu.pk"
    assert profile_data["full_name"] == "NASTP Student"


def test_auth_me_unauthorized(test_client):
    res = test_client.get("/auth/me")
    assert res.status_code == 401
