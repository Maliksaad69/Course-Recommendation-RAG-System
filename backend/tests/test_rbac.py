def test_rbac_admin_and_student_permissions(test_client):
    # 1. Register student user
    student_reg = test_client.post(
        "/auth/register",
        json={
            "email": "student_user@nastp.edu.pk",
            "password": "Password123!",
            "full_name": "Student User",
            "role": "student",
        },
    )
    assert student_reg.status_code == 200
    student_token = student_reg.json()["access_token"]
    assert student_reg.json()["role"] == "student"

    # 2. Student attempts admin action -> 403 Forbidden
    student_headers = {"Authorization": f"Bearer {student_token}"}
    forbidden_res = test_client.post("/admin/reingest", headers=student_headers)
    assert forbidden_res.status_code == 403
    assert "Operation forbidden" in forbidden_res.json()["detail"]

    # 3. Register admin user
    admin_reg = test_client.post(
        "/auth/register",
        json={
            "email": "admin_user@nastp.edu.pk",
            "password": "AdminPassword123!",
            "full_name": "Admin User",
            "role": "admin",
        },
    )
    assert admin_reg.status_code == 200
    admin_token = admin_reg.json()["access_token"]
    assert admin_reg.json()["role"] == "admin"

    # 4. Admin performs admin action -> 200 OK
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    success_res = test_client.post("/admin/reingest", headers=admin_headers)
    assert success_res.status_code == 200
    assert success_res.json()["initiated_by"] == "admin_user@nastp.edu.pk"
