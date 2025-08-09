# locustfile.py

# Import Libraries
from locust import HttpUser, task, between
import random

# Define a user that will simulate requests to the Penguin API
class PenguinUser(HttpUser):
    wait_time = between(1, 3)  # Wait 1–3 sec between requests

    # Simulates a POST request to the /predict endpoint
    @task
    def predict_penguin(self):
        payload = {
            "island": random.choice(["Torgersen", "Biscoe", "Dream"]),
            "bill_length_mm": round(random.uniform(35.0, 60.0), 1),
            "bill_depth_mm": round(random.uniform(13.0, 21.0), 1),
            "flipper_length_mm": random.randint(170, 230),
            "body_mass_g": random.randint(3000, 6000),
            "sex": random.choice(["MALE", "FEMALE"])
        }
        self.client.post("/predict", json=payload)
