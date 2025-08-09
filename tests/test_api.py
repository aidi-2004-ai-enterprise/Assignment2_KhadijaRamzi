# tests/test_api.py

# Import Libraries
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Valid Test
def test_valid_prediction():
    sample_data = {
        "island": "Dream",
        "bill_length_mm": 39.1,
        "bill_depth_mm": 18.7,
        "flipper_length_mm": 181,
        "body_mass_g": 3750,
        "sex": "FEMALE"
    }

    response = client.post("/predict", json=sample_data)
    assert response.status_code == 200
    assert "prediction" in response.json()

# Missing Field Test
def test_missing_field():
    sample_data = {
        "island": "Biscoe",
        "bill_length_mm": 39.1,
        "bill_depth_mm": 18.7,
        "flipper_length_mm": 181,
        # missing body_mass_g
        "sex": "FEMALE"
    }
    response = client.post("/predict", json=sample_data)
    assert response.status_code == 422  # validation error

# Invalid Type Test
def test_invalid_type():
    sample_data = {
        "island": "Dream",
        "bill_length_mm": "long",
        "bill_depth_mm": 18.7,
        "flipper_length_mm": 181,
        "body_mass_g": 3750,
        "sex": "MALE"
    }
    response = client.post("/predict", json=sample_data)
    assert response.status_code == 422  # invalid data type

# Edge Case Test
def test_out_of_range_value():
    sample_data = {
        "island": "Torgersen",
        "bill_length_mm": -50,
        "bill_depth_mm": 18.7,
        "flipper_length_mm": 181,
        "body_mass_g": -1000,
        "sex": "FEMALE"
    }
    response = client.post("/predict", json=sample_data)
    assert response.status_code == 200
    assert "prediction" in response.json()
