
import os
import requests
from datetime import datetime, timezone

API_KEY = os.environ["EBIRD_API_KEY"]

# Putnam County, Tennessee
REGION = "US-TN-133"

url = f"https://api.ebird.org/v2/data/obs/{REGION}/recent/notable"

headers = {
    "X-eBirdApiToken": API_KEY
}

params = {
    "back": 14,
    "detail": "full"
}

response = requests.get(
    url,
    headers=headers,
    params=params,
    timeout=30
)

response.raise_for_status()

observations = response.json()

print(f"eBird returned {len(observations)} notable observations.")

for bird in observations:
    species = bird.get("comName", "Unknown species")
    location = bird.get("locName", "Unknown location")
    date = bird.get("obsDt", "Unknown date")
    observer = bird.get("userDisplayName", "Unknown observer")

    print("-" * 50)
    print(f"Species: {species}")
    print(f"Location: {location}")
    print(f"Date: {date}")
    print(f"Observer: {observer}")
    print(f"Checklist: {bird.get('subID', 'Unavailable')}")
