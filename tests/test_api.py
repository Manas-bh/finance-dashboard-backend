from datetime import date
from uuid import uuid4


def test_login_success_invalid_password_and_inactive_user(client, seeded_users):
    success = client.post(
        "/auth/login",
        json={
            "email": seeded_users["admin"]["email"],
            "password": seeded_users["admin"]["password"],
        },
    )
    assert success.status_code == 200
    assert success.json()["token_type"] == "bearer"
    assert success.json()["access_token"]

    invalid = client.post(
        "/auth/login",
        json={
            "email": seeded_users["admin"]["email"],
            "password": "wrong-password",
        },
    )
    assert invalid.status_code == 401
    assert invalid.json()["error"] == "Invalid credentials"

    inactive = client.post(
        "/auth/login",
        json={
            "email": seeded_users["inactive"]["email"],
            "password": seeded_users["inactive"]["password"],
        },
    )
    assert inactive.status_code == 403
    assert inactive.json()["error"] == "User account is inactive"


def test_access_control_and_role_status_changes_take_effect(client, seeded_users, auth_headers):
    admin_headers = auth_headers(
        seeded_users["admin"]["email"],
        seeded_users["admin"]["password"],
    )
    analyst_headers = auth_headers(
        seeded_users["analyst"]["email"],
        seeded_users["analyst"]["password"],
    )
    viewer_headers = auth_headers(
        seeded_users["viewer"]["email"],
        seeded_users["viewer"]["password"],
    )

    viewer_create = client.post(
        "/records/",
        json={
            "amount": 120.0,
            "type": "expense",
            "category": "Food",
            "date": "2024-01-10",
            "notes": "Lunch",
        },
        headers=viewer_headers,
    )
    assert viewer_create.status_code == 403

    analyst_records = client.get("/records/", headers=analyst_headers)
    assert analyst_records.status_code == 200

    analyst_user_patch = client.patch(
        f"/users/{seeded_users['viewer']['id']}",
        json={"role": "admin"},
        headers=analyst_headers,
    )
    assert analyst_user_patch.status_code == 403

    downgrade = client.patch(
        f"/users/{seeded_users['analyst']['id']}",
        json={"role": "viewer"},
        headers=admin_headers,
    )
    assert downgrade.status_code == 200
    assert downgrade.json()["role"] == "viewer"

    stale_analyst_token = client.get("/records/", headers=analyst_headers)
    assert stale_analyst_token.status_code == 403

    deactivate = client.patch(
        f"/users/{seeded_users['viewer']['id']}",
        json={"is_active": False},
        headers=admin_headers,
    )
    assert deactivate.status_code == 200
    assert deactivate.json()["is_active"] is False

    stale_viewer_token = client.get("/dashboard/summary", headers=viewer_headers)
    assert stale_viewer_token.status_code == 403
    assert stale_viewer_token.json()["error"] == "User account is inactive"


def test_user_management_validation_and_duplicate_email_handling(client, seeded_users, auth_headers):
    admin_headers = auth_headers(
        seeded_users["admin"]["email"],
        seeded_users["admin"]["password"],
    )

    invalid_user = client.post(
        "/users/",
        json={
            "name": "Bad User",
            "email": "not-an-email",
            "password": "123",
            "role": "viewer",
        },
        headers=admin_headers,
    )
    assert invalid_user.status_code == 422

    created = client.post(
        "/users/",
        json={
            "name": "New Viewer",
            "email": "newviewer@example.com",
            "password": "strongpass",
            "role": "viewer",
        },
        headers=admin_headers,
    )
    assert created.status_code == 200
    created_user = created.json()
    assert created_user["email"] == "newviewer@example.com"
    assert "password" not in created_user

    duplicate_create = client.post(
        "/users/",
        json={
            "name": "Duplicate",
            "email": seeded_users["analyst"]["email"],
            "password": "strongpass",
            "role": "viewer",
        },
        headers=admin_headers,
    )
    assert duplicate_create.status_code == 409
    assert duplicate_create.json()["error"] == "Email already exists"

    duplicate_update = client.patch(
        f"/users/{created_user['id']}",
        json={"email": seeded_users["analyst"]["email"]},
        headers=admin_headers,
    )
    assert duplicate_update.status_code == 409

    unknown_patch_field = client.patch(
        f"/users/{created_user['id']}",
        json={"unknown": "value"},
        headers=admin_headers,
    )
    assert unknown_patch_field.status_code == 422

    missing_user = client.patch(
        f"/users/{uuid4()}",
        json={"role": "viewer"},
        headers=admin_headers,
    )
    assert missing_user.status_code == 404


def test_record_crud_filters_and_validation(client, seeded_users, auth_headers):
    admin_headers = auth_headers(
        seeded_users["admin"]["email"],
        seeded_users["admin"]["password"],
    )
    analyst_headers = auth_headers(
        seeded_users["analyst"]["email"],
        seeded_users["analyst"]["password"],
    )

    invalid_record = client.post(
        "/records/",
        json={
            "amount": 0,
            "type": "bonus",
            "category": "",
            "date": "2024-01-01",
        },
        headers=admin_headers,
    )
    assert invalid_record.status_code == 422

    income = client.post(
        "/records/",
        json={
            "amount": 1500.0,
            "type": "income",
            "category": "Salary",
            "date": "2024-01-05",
            "notes": "Monthly salary",
        },
        headers=admin_headers,
    )
    assert income.status_code == 200
    income_record = income.json()

    expense = client.post(
        "/records/",
        json={
            "amount": 250.0,
            "type": "expense",
            "category": "Food",
            "date": "2024-01-07",
            "notes": "Groceries",
        },
        headers=admin_headers,
    )
    assert expense.status_code == 200
    expense_record = expense.json()

    list_records = client.get("/records/", headers=analyst_headers)
    assert list_records.status_code == 200
    assert len(list_records.json()) == 2

    get_single = client.get(f"/records/{income_record['id']}", headers=analyst_headers)
    assert get_single.status_code == 200
    assert get_single.json()["category"] == "Salary"

    filtered = client.get("/records/?type=expense", headers=analyst_headers)
    assert filtered.status_code == 200
    assert len(filtered.json()) == 1
    assert filtered.json()[0]["id"] == expense_record["id"]

    date_filtered = client.get(
        "/records/?start_date=2024-01-06&end_date=2024-01-31",
        headers=analyst_headers,
    )
    assert date_filtered.status_code == 200
    assert len(date_filtered.json()) == 1
    assert date_filtered.json()[0]["id"] == expense_record["id"]

    invalid_update = client.put(
        f"/records/{income_record['id']}",
        json={"user_id": seeded_users["viewer"]["id"]},
        headers=admin_headers,
    )
    assert invalid_update.status_code == 422

    updated = client.put(
        f"/records/{income_record['id']}",
        json={"notes": "Updated salary note", "category": "Compensation"},
        headers=admin_headers,
    )
    assert updated.status_code == 200
    assert updated.json()["category"] == "Compensation"

    deleted = client.delete(f"/records/{expense_record['id']}", headers=admin_headers)
    assert deleted.status_code == 200

    missing_record = client.get(f"/records/{expense_record['id']}", headers=analyst_headers)
    assert missing_record.status_code == 404


def test_dashboard_endpoints_return_expected_aggregates(
    client,
    seeded_users,
    auth_headers,
    seed_records,
):
    seed_records(
        [
            {
                "user_id": seeded_users["admin"]["id"],
                "amount": 1000.0,
                "type": "income",
                "category": "Salary",
                "date": date(2024, 1, 10),
                "notes": "January salary",
            },
            {
                "user_id": seeded_users["admin"]["id"],
                "amount": 250.0,
                "type": "expense",
                "category": "Food",
                "date": date(2024, 1, 11),
                "notes": "Groceries",
            },
            {
                "user_id": seeded_users["analyst"]["id"],
                "amount": 100.0,
                "type": "expense",
                "category": "Transport",
                "date": date(2024, 2, 1),
                "notes": "Fuel",
            },
            {
                "user_id": seeded_users["analyst"]["id"],
                "amount": 75.0,
                "type": "expense",
                "category": "Utilities",
                "date": date(2024, 2, 4),
                "notes": "Internet",
            },
            {
                "user_id": seeded_users["viewer"]["id"],
                "amount": 500.0,
                "type": "income",
                "category": "Freelance",
                "date": date(2024, 2, 7),
                "notes": "Side project",
            },
            {
                "user_id": seeded_users["viewer"]["id"],
                "amount": 60.0,
                "type": "expense",
                "category": "Food",
                "date": date(2024, 2, 8),
                "notes": "Dinner",
            },
        ]
    )

    viewer_headers = auth_headers(
        seeded_users["viewer"]["email"],
        seeded_users["viewer"]["password"],
    )
    analyst_headers = auth_headers(
        seeded_users["analyst"]["email"],
        seeded_users["analyst"]["password"],
    )

    summary = client.get("/dashboard/summary", headers=viewer_headers)
    assert summary.status_code == 200
    assert summary.json() == {
        "total_income": 1500.0,
        "total_expense": 485.0,
        "net_balance": 1015.0,
    }

    recent = client.get("/dashboard/recent", headers=viewer_headers)
    assert recent.status_code == 200
    assert len(recent.json()) == 5

    viewer_categories = client.get("/dashboard/categories", headers=viewer_headers)
    assert viewer_categories.status_code == 403

    categories = client.get("/dashboard/categories", headers=analyst_headers)
    assert categories.status_code == 200
    category_totals = {item["category"]: item["total"] for item in categories.json()}
    assert category_totals == {
        "Food": 310.0,
        "Freelance": 500.0,
        "Salary": 1000.0,
        "Transport": 100.0,
        "Utilities": 75.0,
    }

    trends = client.get("/dashboard/trends", headers=analyst_headers)
    assert trends.status_code == 200
    trend_totals = {item["month"]: item["total"] for item in trends.json()}
    assert trend_totals == {
        "2024-01": 1250.0,
        "2024-02": 735.0,
    }
