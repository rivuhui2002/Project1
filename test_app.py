import pytest
from app import create_app, db, User, Donation, current_utc_time
from datetime import timedelta
from werkzeug.security import generate_password_hash


@pytest.fixture()
def app():
    test_app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test-secret",
        "SQLALCHEMY_DATABASE_URI": "sqlite://",
    })
    with test_app.app_context():
        db.drop_all()
        db.create_all()
        donor = User(name="Test Donor", email="donor@test.com",
                     password=generate_password_hash("password123"), role="donor")
        ngo = User(name="Test NGO", email="ngo@test.com",
                   password=generate_password_hash("password123"), role="ngo")
        db.session.add_all([donor, ngo])
        db.session.commit()
        db.session.add(Donation(
            donor_id=donor.id, donor_name=donor.name,
            food_name="Rice", quantity="10 meals", location="Kolkata",
            expires_at=current_utc_time() + timedelta(days=1),
        ))
        db.session.commit()
    yield test_app
    with test_app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def login(client, email):
    return client.post("/login", data={
        "email": email, "password": "password123"
    }, follow_redirects=True)


def test_public_api_lists_donations(client):
    response = client.get("/api/donations")
    assert response.status_code == 200
    assert response.json[0]["food_name"] == "Rice"


def test_donor_can_create_donation(client):
    login(client, "donor@test.com")
    future = (current_utc_time() + timedelta(days=2)).isoformat()
    response = client.post("/api/donations", json={
        "food_name": "Bread", "quantity": "5 packs",
        "location": "Howrah", "expires_at": future
    })
    assert response.status_code == 201
    assert response.json["food_name"] == "Bread"


def test_ngo_can_claim_and_complete(client):
    login(client, "ngo@test.com")
    claim_response = client.post("/api/donations/1/claim")
    assert claim_response.status_code == 200
    complete_response = client.post("/api/donations/1/complete")
    assert complete_response.status_code == 200
    assert complete_response.json["status"] == "Completed"


def test_unauthenticated_donor_api_create_is_rejected(client):
    response = client.post("/api/donations", json={})
    assert response.status_code == 401
