import pytest
from fastapi import Depends, FastAPI, HTTPException
from fastapi.testclient import TestClient

from app.api.auth import get_current_admin, get_current_customer
from app.core.database import get_db
from app.core.security import create_access_token, hash_password
from app.models.user import User


def make_user(role):
    return User(
        name="Test User",
        email=f"{role}@example.com",
        password_hash=hash_password("a-strong-test-password"),
        role=role,
    )


def test_customer_dependency_allows_customers_and_rejects_admins():
    customer = make_user("customer")
    admin = make_user("admin")

    assert get_current_customer(customer) is customer
    with pytest.raises(HTTPException) as error:
        get_current_customer(admin)
    assert error.value.status_code == 403


def test_admin_dependency_allows_admins_and_rejects_customers():
    customer = make_user("customer")
    admin = make_user("admin")

    assert get_current_admin(admin) is admin
    with pytest.raises(HTTPException) as error:
        get_current_admin(customer)
    assert error.value.status_code == 403


def test_role_dependencies_return_403_for_disallowed_api_access(client_and_session):
    _, session = client_and_session
    customer = make_user("customer")
    admin = make_user("admin")
    session.add_all([customer, admin])
    session.commit()

    protected_app = FastAPI()
    from app.main import app

    protected_app.dependency_overrides.update(app.dependency_overrides)

    @protected_app.get("/admin-only")
    def admin_only(user: User = Depends(get_current_admin)):
        return {"email": user.email}

    @protected_app.get("/customer-only")
    def customer_only(user: User = Depends(get_current_customer)):
        return {"email": user.email}

    with TestClient(protected_app) as client:
        customer_token = create_access_token(str(customer.id), customer.role)
        admin_token = create_access_token(str(admin.id), admin.role)
        denied_admin = client.get(
            "/admin-only",
            headers={"Authorization": f"Bearer {customer_token}"},
        )
        denied_customer = client.get(
            "/customer-only",
            headers={"Authorization": f"Bearer {admin_token}"},
        )

    assert denied_admin.status_code == 403
    assert denied_customer.status_code == 403


def test_first_admin_bootstrap_creates_only_one_admin(client_and_session):
    _, session = client_and_session
    from app.core.admin_bootstrap import create_first_admin

    admin = create_first_admin(
        session,
        name="Initial Admin",
        email="admin@example.com",
        password="a-strong-admin-password",
    )

    assert admin.role == "admin"
    assert admin.password_hash != "a-strong-admin-password"
    with pytest.raises(ValueError, match="already exists"):
        create_first_admin(
            session,
            name="Second Admin",
            email="second@example.com",
            password="another-strong-admin-password",
        )
