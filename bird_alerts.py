
import os
import requests

API_KEY = os.environ["EBIRD_API_KEY"]

# Upper Cumberland counties and eBird region codes
COUNTIES = {
    "Cannon": "US-TN-015",
    "Clay": "US-TN-027",
    "Cumberland": "US-TN-035",
    "DeKalb": "US-TN-041",
    "Fentress": "US-TN-049",
    "Jackson": "US-TN-087",
    "Macon": "US-TN-111",
    "Overton": "US-TN-133",
    "Pickett": "US-TN-137",
    "Putnam": "US-TN-141",
    "Smith": "US-TN-159",
    "Van Buren": "US-TN-175",
    "Warren": "US-TN-177",
    "White": "US-TN-185"
}

HEADERS = {
    "X-eBirdApiToken": API_KEY
}

observations = {}
total_retrieved = 0

print("UPPER CUMBERLAND BIRD ALERT SYSTEM")
print("=" * 50)

for county, region in COUNTIES.items():

    url = (
        f"https://api.ebird.org/v2/data/obs/"
        f"{region}/recent/notable"
    )

    params = {
        "back": 14,
        "detail": "full"
    }

    response = requests.get(
        url,
        headers=HEADERS,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    records = response.json()
    total_retrieved += len(records)

    print(f"{county}: {len(records)} notable observations")

    for bird in records:

        # Prevent duplicate observations
        key = (
            bird.get("subID"),
            bird.get("speciesCode"),
            bird.get("obsDt"),
            bird.get("locId")
        )

        if key not in observations:
            bird["county"] = county
            observations[key] = bird

print("=" * 50)
print(f"Counties checked: {len(COUNTIES)}")
print(f"Records retrieved: {total_retrieved}")
print(f"Unique observations: {len(observations)}")

print("\nNOTABLE BIRD OBSERVATIONS")
print("=" * 50)

for bird in sorted(
    observations.values(),
    key=lambda x: x.get("obsDt", ""),
    reverse=True
):

    print("-" * 50)
    print(f"Species: {bird.get('comName', 'Unknown')}")
    print(f"County: {bird.get('county', 'Unknown')}")
    print(f"Location: {bird.get('locName', 'Unknown')}")
    print(f"Date: {bird.get('obsDt', 'Unknown')}")
    print(f"Observer: {bird.get('userDisplayName', 'Unknown')}")
    print(f"Checklist: {bird.get('subID', 'Unavailable')}")

print("\nBird alert check completed successfully.")
