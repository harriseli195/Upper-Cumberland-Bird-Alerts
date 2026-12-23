
import os
import requests

API_KEY = os.environ["EBIRD_API_KEY"]

# Upper Cumberland counties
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
print("=" * 60)

# Retrieve notable observations from each county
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

        # Identify individual observations
        key = (
            bird.get("subID"),
            bird.get("speciesCode"),
            bird.get("obsDt"),
            bird.get("locId")
        )

        if key not in observations:
            bird["county"] = county
            observations[key] = bird

# Organize results
reviewed = []
unreviewed = []

for bird in observations.values():

    if bird.get("obsReviewed") is True:
        reviewed.append(bird)
    else:
        unreviewed.append(bird)

# Sort newest observations first
reviewed.sort(
    key=lambda x: x.get("obsDt", ""),
    reverse=True
)

unreviewed.sort(
    key=lambda x: x.get("obsDt", ""),
    reverse=True
)

print("\n" + "=" * 60)
print("REGIONAL SUMMARY")
print("=" * 60)

print(f"Counties checked: {len(COUNTIES)}")
print(f"Total records retrieved: {total_retrieved}")
print(f"Unique observations: {len(observations)}")
print(f"Reviewed observations: {len(reviewed)}")
print(f"Unreviewed observations: {len(unreviewed)}")

# Display observations
def display_observations(title, records):

    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

    if not records:
        print("No observations found.")
        return

    for bird in records:

        print("-" * 60)
        print(f"Species: {bird.get('comName', 'Unknown')}")
        print(f"County: {bird.get('county', 'Unknown')}")
        print(f"Location: {bird.get('locName', 'Unknown')}")
        print(f"Date: {bird.get('obsDt', 'Unknown')}")
        print(f"Observer: {bird.get('userDisplayName', 'Unknown')}")

        status = (
            "Reviewed"
            if bird.get("obsReviewed") is True
            else "Not yet reviewed"
        )

        print(f"Review status: {status}")

        checklist = bird.get("subID")

        if checklist:
            print(
                "Checklist: "
                f"https://ebird.org/checklist/{checklist}"
            )

# Print reports
display_observations(
    "REVIEWED NOTABLE OBSERVATIONS",
    reviewed
)

display_observations(
    "UNREVIEWED NOTABLE OBSERVATIONS",
    unreviewed
)

print("\n" + "=" * 60)
print("BIRD ALERT CHECK COMPLETED SUCCESSFULLY")
print("=" * 60)
