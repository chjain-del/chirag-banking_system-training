
from fastapi import status

from app.main import app
from app.dependencies.auth import get_current_user
from app.modules.auth import service
from app.core.security import verify_password


BASE_URL = "/api/v1/auth"


# ---------------- LOGIN TESTS ----------------

def test_login_success(client, test_user):
    response = client.post(
        f"{BASE_URL}/login",
        data={
            "username": test_user.email,
            "password": "Test@123"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client, test_user):
    response = client.post(
        f"{BASE_URL}/login",
        data={
            "username": test_user.email,
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_inactive_user(client, test_user):
    test_user.is_active = False

    response = client.post(
        f"{BASE_URL}/login",
        data={
            "username": test_user.email,
            "password": "Test@123"
        }
    )

    assert response.status_code == 401


# ---------------- LOGOUT TESTS ----------------

def test_logout_success(client, monkeypatch):
    monkeypatch.setattr(
        service,
        "logout_user",
        lambda access_token, refresh_token: True
    )

    response = client.post(
        f"{BASE_URL}/logout",
        headers={"Authorization": "Bearer test-access-token"},
        json={"refresh_token": "test-refresh-token"}
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Logout successful"


def test_logout_invalid_token(client, monkeypatch):
    monkeypatch.setattr(
        service,
        "logout_user",
        lambda access_token, refresh_token: False
    )

    response = client.post(
        f"{BASE_URL}/logout",
        headers={"Authorization": "Bearer test-access-token"},
        json={"refresh_token": "invalid-refresh-token"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"


def test_logout_without_access_token(client):
    response = client.post(
        f"{BASE_URL}/logout",
        json={"refresh_token": "test-refresh-token"}
    )

    assert response.status_code == 401


# ---------------- REFRESH TOKEN TESTS ----------------

def test_refresh_token_success(client, monkeypatch):
    monkeypatch.setattr(
        service,
        "refresh_user_token",
        lambda db, refresh_token: {
            "access_token": "new-access-token",
            "refresh_token": "new-refresh-token",
            "token_type": "bearer"
        }
    )

    response = client.post(
        f"{BASE_URL}/refresh",
        json={"refresh_token": "valid-refresh-token"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["access_token"] == "new-access-token"
    assert data["refresh_token"] == "new-refresh-token"
    assert data["token_type"] == "bearer"


def test_refresh_token_invalid(client, monkeypatch):
    monkeypatch.setattr(
        service,
        "refresh_user_token",
        lambda db, refresh_token: None
    )

    response = client.post(
        f"{BASE_URL}/refresh",
        json={"refresh_token": "invalid-refresh-token"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired refresh token"


# ---------------- FORGOT PASSWORD TESTS ----------------

def test_forgot_password_success(client, monkeypatch):
    called = {}

    def mock_forgot_password(db, email):
        called["email"] = email

    monkeypatch.setattr(
        service,
        "forgot_password",
        mock_forgot_password
    )

    response = client.post(
        f"{BASE_URL}/forgot-password",
        json={"email": "TESTUSER@example.com"}
    )

    assert response.status_code == 200
    assert "OTP has been generated" in response.json()["message"]
    assert called["email"] == "testuser@example.com"


def test_forgot_password_invalid_email(client):
    response = client.post(
        f"{BASE_URL}/forgot-password",
        json={"email": "invalid-email"}
    )

    assert response.status_code == 422


# ---------------- VERIFY OTP TESTS ----------------

def test_verify_otp_success(client, monkeypatch):
    monkeypatch.setattr(
        service,
        "verify_password_otp",
        lambda email, otp: "valid-reset-token"
    )

    response = client.post(
        f"{BASE_URL}/verify-otp",
        json={
            "email": "testuser@example.com",
            "otp": "123456"
        }
    )

    assert response.status_code == 200
    assert response.json()["reset_token"] == "valid-reset-token"


def test_verify_otp_invalid(client, monkeypatch):
    monkeypatch.setattr(
        service,
        "verify_password_otp",
        lambda email, otp: None
    )

    response = client.post(
        f"{BASE_URL}/verify-otp",
        json={
            "email": "testuser@example.com",
            "otp": "123456"
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid or expired OTP"


def test_verify_otp_invalid_format(client):
    response = client.post(
        f"{BASE_URL}/verify-otp",
        json={
            "email": "testuser@example.com",
            "otp": "12345"
        }
    )

    assert response.status_code == 422


# ---------------- RESET PASSWORD TESTS ----------------

def test_reset_password_success(client, monkeypatch):
    monkeypatch.setattr(
        service,
        "reset_password",
        lambda db, reset_token, new_password: True
    )

    response = client.post(
        f"{BASE_URL}/reset-password",
        json={
            "reset_token": "valid-reset-token",
            "new_password": "NewPassword@123",
            "confirm_password": "NewPassword@123"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Password changed successfully" or \
           response.json()["message"] == "Password reset successfully"


def test_reset_password_invalid_token(client, monkeypatch):
    monkeypatch.setattr(
        service,
        "reset_password",
        lambda db, reset_token, new_password: False
    )

    response = client.post(
        f"{BASE_URL}/reset-password",
        json={
            "reset_token": "invalid-token",
            "new_password": "NewPassword@123",
            "confirm_password": "NewPassword@123"
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid or expired reset token"


def test_reset_password_mismatched_passwords(client):
    response = client.post(
        f"{BASE_URL}/reset-password",
        json={
            "reset_token": "valid-reset-token",
            "new_password": "NewPassword@123",
            "confirm_password": "DifferentPassword@123"
        }
    )

    assert response.status_code == 422


# ---------------- CHANGE PASSWORD TESTS ----------------

def test_change_password_success(client, test_user):
    app.dependency_overrides[get_current_user] = lambda: test_user

    try:
        response = client.post(
            f"{BASE_URL}/change-password",
            json={
                "old_password": "Test@123",
                "new_password": "NewPassword@123",
                "confirm_password": "NewPassword@123"
            }
        )

        assert response.status_code == 200
        assert response.json()["message"] == "Password changed successfully"
        assert verify_password(
            "NewPassword@123",
            test_user.hashed_password
        )
    finally:
        app.dependency_overrides.pop(get_current_user, None)


def test_change_password_wrong_old_password(client, test_user):
    app.dependency_overrides[get_current_user] = lambda: test_user

    try:
        response = client.post(
            f"{BASE_URL}/change-password",
            json={
                "old_password": "WrongOldPassword",
                "new_password": "NewPassword@123",
                "confirm_password": "NewPassword@123"
            }
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "Old password is incorrect"
    finally:
        app.dependency_overrides.pop(get_current_user, None)


def test_change_password_mismatched_passwords(client, test_user):
    app.dependency_overrides[get_current_user] = lambda: test_user

    try:
        response = client.post(
            f"{BASE_URL}/change-password",
            json={
                "old_password": "Test@123",
                "new_password": "NewPassword@123",
                "confirm_password": "DifferentPassword@123"
            }
        )

        assert response.status_code == 422
    finally:
        app.dependency_overrides.pop(get_current_user, None)


def test_change_password_same_old_and_new_password(client, test_user):
    app.dependency_overrides[get_current_user] = lambda: test_user

    try:
        response = client.post(
            f"{BASE_URL}/change-password",
            json={
                "old_password": "Test@123",
                "new_password": "Test@123",
                "confirm_password": "Test@123"
            }
        )

        assert response.status_code == 422
    finally:
        app.dependency_overrides.pop(get_current_user, None)
