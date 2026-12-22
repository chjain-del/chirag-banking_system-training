
# ==========================================
# 1. USER REGISTRATION TESTS
# ==========================================

def test_user_registration_success(client):
    response = client.post(
        "/api/v1/users/register",
        json={
            "full_name": "New Test User",
            "email": "newuser@example.com",
            "phone": "9876543212",
            "password": "Test@123"
        }
    )

    assert response.status_code == 201
    assert response.json()["email"] == "newuser@example.com"
    assert response.json()["role"] == "customer"
    assert "hashed_password" not in response.json()


def test_user_registration_duplicate_email(client, test_user):
    response = client.post(
        "/api/v1/users/register",
        json={
            "full_name": "Another User",
            "email": test_user.email,
            "phone": "9876543213",
            "password": "Test@123"
        }
    )

    assert response.status_code == 409


def test_user_registration_duplicate_phone(client, test_user):
    response = client.post(
        "/api/v1/users/register",
        json={
            "full_name": "Another User",
            "email": "another@example.com",
            "phone": test_user.phone,
            "password": "Test@123"
        }
    )

    assert response.status_code == 409


def test_user_registration_invalid_email(client):
    response = client.post(
        "/api/v1/users/register",
        json={
            "full_name": "Invalid User",
            "email": "invalid-email",
            "phone": "9876543214",
            "password": "Test@123"
        }
    )

    assert response.status_code == 422


# ==========================================
# 2. GET USER TESTS
# ==========================================

def test_get_all_users(admin_client):
    response = admin_client.get("/api/v1/users/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_user_by_id(customer_client, test_user):
    response = customer_client.get(
        f"/api/v1/users/{test_user.id}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == test_user.id


def test_get_non_existing_user(customer_client):
    response = customer_client.get("/api/v1/users/999999")

    assert response.status_code == 404


def test_customer_cannot_access_other_user(customer_client, admin_user):
    response = customer_client.get(
        f"/api/v1/users/{admin_user.id}"
    )

    assert response.status_code == 403


# ==========================================
# 3. UPDATE USER TESTS
# ==========================================

def test_update_user_success(admin_client, test_user):
    response = admin_client.put(
        f"/api/v1/users/{test_user.id}",
        json={
            "full_name": "Updated Test User",
            "email": "updated@example.com",
            "phone": "9876543215"
        }
    )

    assert response.status_code == 200
    assert response.json()["full_name"] == "Updated Test User"
    assert response.json()["email"] == "updated@example.com"


def test_update_user_duplicate_email(admin_client, test_user, admin_user):
    response = admin_client.put(
        f"/api/v1/users/{test_user.id}",
        json={
            "full_name": "Updated User",
            "email": admin_user.email,
            "phone": "9876543216"
        }
    )

    assert response.status_code == 409


def test_update_non_existing_user(admin_client):
    response = admin_client.put(
        "/api/v1/users/999999",
        json={
            "full_name": "Updated User",
            "email": "updated2@example.com",
            "phone": "9876543217"
        }
    )

    assert response.status_code == 404


def test_partial_update_user(admin_client, test_user):
    response = admin_client.patch(
        f"/api/v1/users/{test_user.id}",
        json={
            "full_name": "Partially Updated User"
        }
    )

    assert response.status_code == 200
    assert response.json()["full_name"] == "Partially Updated User"


def test_partial_update_duplicate_email(
    admin_client, test_user, admin_user
):
    response = admin_client.patch(
        f"/api/v1/users/{test_user.id}",
        json={
            "email": admin_user.email
        }
    )

    assert response.status_code == 409


def test_partial_update_non_existing_user(admin_client):
    response = admin_client.patch(
        "/api/v1/users/999999",
        json={
            "full_name": "Updated User"
        }
    )

    assert response.status_code == 404


# ==========================================
# 4. ACTIVATE / DEACTIVATE TESTS
# ==========================================

def test_deactivate_user(admin_client, test_user):
    response = admin_client.patch(
        f"/api/v1/users/{test_user.id}/deactivate"
    )

    assert response.status_code == 200
    assert response.json()["user"]["is_active"] is False


def test_activate_user(admin_client, test_user):
    test_user.is_active = False

    response = admin_client.patch(
        f"/api/v1/users/{test_user.id}/activate"
    )

    assert response.status_code == 200
    assert response.json()["user"]["is_active"] is True


def test_get_active_users(admin_client):
    response = admin_client.get("/api/v1/users/active")

    assert response.status_code == 200
    assert isinstance(response.json(), list)

    for user in response.json():
        assert user["is_active"] is True


def test_get_deactivated_users(admin_client, test_user):
    test_user.is_active = False

    response = admin_client.get("/api/v1/users/deactivated")

    assert response.status_code == 200

    for user in response.json():
        assert user["is_active"] is False


# ==========================================
# 5. DELETE USER TESTS
# ==========================================

def test_delete_user(admin_client, test_user):
    response = admin_client.delete(
        f"/api/v1/users/{test_user.id}"
    )

    assert response.status_code == 200
    assert response.json()["message"] == "User deleted successfully"


def test_delete_non_existing_user(admin_client):
    response = admin_client.delete("/api/v1/users/999999")

    assert response.status_code == 404


# ==========================================
# 6. AUTHORIZATION TESTS
# ==========================================

def test_get_my_profile(customer_client, test_user):
    response = customer_client.get("/api/v1/users/me")

    assert response.status_code == 200
    assert response.json()["email"] == test_user.email


def test_admin_only_as_admin(admin_client, admin_user):
    response = admin_client.get("/api/v1/users/admin-only")

    assert response.status_code == 200
    assert response.json()["message"] == "Welcome Admin"


def test_admin_only_as_customer(customer_client):
    response = customer_client.get("/api/v1/users/admin-only")

    assert response.status_code == 403


# ==========================================
# 7. STAFF CREATION TESTS
# ==========================================

def test_create_staff_user(admin_client):
    response = admin_client.post(
        "/api/v1/users/staff",
        json={
            "full_name": "Test Employee",
            "email": "employee@example.com",
            "phone": "9876543218",
            "password": "Employee@123",
            "role": "employee"
        }
    )

    assert response.status_code == 201
    assert response.json()["role"] == "employee"


def test_create_staff_duplicate_email(
    admin_client, test_user
):
    response = admin_client.post(
        "/api/v1/users/staff",
        json={
            "full_name": "Duplicate Employee",
            "email": test_user.email,
            "phone": "9876543219",
            "password": "Employee@123",
            "role": "employee"
        }
    )

    assert response.status_code == 409


def test_customer_cannot_create_staff(customer_client):
    response = customer_client.post(
        "/api/v1/users/staff",
        json={
            "full_name": "Unauthorized Employee",
            "email": "unauthorized@example.com",
            "phone": "9876543220",
            "password": "Employee@123",
            "role": "employee"
        }
    )

    assert response.status_code == 403
