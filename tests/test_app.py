import pytest
from fastapi.testclient import TestClient

import src.app as app_module


ACTIVITY_NAME = "Chess Club"
ACTIVITY_URL = "/activities/Chess%20Club/signup"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        app_module,
        "activities",
        {
            ACTIVITY_NAME: {
                "description": "Test activity",
                "schedule": "Mondays",
                "max_participants": 2,
                "participants": ["first@mergington.edu"],
            }
        },
    )
    with TestClient(app_module.app) as test_client:
        yield test_client


def test_get_activities_returns_activity_data(client):
    # Arrange
    expected_participants = ["first@mergington.edu"]

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json()[ACTIVITY_NAME]["participants"] == expected_participants


def test_signup_adds_participant(client):
    # Arrange
    email = "new@mergington.edu"

    # Act
    response = client.post(
        ACTIVITY_URL,
        params={"email": email},
    )
    activities_response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for {ACTIVITY_NAME}"}
    assert activities_response.json()[ACTIVITY_NAME]["participants"] == [
        "first@mergington.edu",
        email,
    ]


def test_signup_rejects_duplicate_participant(client):
    # Arrange
    email = "first@mergington.edu"

    # Act
    response = client.post(
        ACTIVITY_URL,
        params={"email": email},
    )
    activities_response = client.get("/activities")

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up for this activity"
    assert activities_response.json()[ACTIVITY_NAME]["participants"] == [email]


def test_signup_rejects_unknown_activity(client):
    # Arrange
    email = "new@mergington.edu"

    # Act
    response = client.post(
        "/activities/Unknown/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_participant(client):
    # Arrange
    email = "first@mergington.edu"

    # Act
    response = client.delete(
        ACTIVITY_URL,
        params={"email": email},
    )
    activities_response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from {ACTIVITY_NAME}"}
    assert activities_response.json()[ACTIVITY_NAME]["participants"] == []


def test_unregister_rejects_missing_participant(client):
    # Arrange
    email = "missing@mergington.edu"

    # Act
    response = client.delete(
        ACTIVITY_URL,
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"


def test_unregister_rejects_unknown_activity(client):
    # Arrange
    email = "first@mergington.edu"

    # Act
    response = client.delete(
        "/activities/Unknown/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
