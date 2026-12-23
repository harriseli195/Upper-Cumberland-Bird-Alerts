
import os
import requests

# ============================================================
# UPPER CUMBERLAND BIRD ALERT SYSTEM
# ============================================================

API_KEY = os.environ["EBIRD_API_KEY"]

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

LOOKBACK_DAYS = 14

observations = {}
total_retrieved = 0
failed_counties = []

print("=" * 60)
print("UPPER CUMBERLAND BIRD ALERT SYSTEM")
print("=" * 60)

# ============================================================
# RETRIEVE EBIRD NOTABLE OBSERVATIONS
# ============================================================

for county, region in COUNTIES.items():

    url = (
        f"https://api.ebird.org/v2/data/obs/"
        f"{region}/recent/notable"
    )

    params = {
        "back": LOOKBACK_DAYS,
        "detail": "full"
    }

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        records = response.json()
        total_retrieved += len(records)

        print(
            f"{county}: "
            f"{len(records)} notable observations"
        )

        for bird in records:

            key = (
                bird.get("subID"),
                bird.get("speciesCode"),
                bird.get("obsDt"),
                bird.get("locId")
            )

            if key not in observations:
                bird["county"] = county
                observations[key] = bird

    except requests.RequestException as error:

        failed_counties.append(county)

        print(f"ERROR retrieving {county}: {error}")

# ============================================================
# ORGANIZE OBSERVATIONS
# ============================================================

reviewed = []
unreviewed = []

for bird in observations.values():

    if bird.get("obsReviewed") is True:
        reviewed.append(bird)
    else:
        unreviewed.append(bird)

# Sort observations by date
reviewed.sort(
    key=lambda bird: bird.get("obsDt", ""),
    reverse=True
)

unreviewed.sort(
    key=lambda bird: bird.get("obsDt", ""),
    reverse=True
)

# ============================================================
# REGIONAL SUMMARY
# ============================================================

print("\n" + "=" * 60)
print("REGIONAL SUMMARY")
print("=" * 60)

print(f"Counties requested: {len(COUNTIES)}")
print(f"Counties failed: {len(failed_counties)}")
print(f"Total records retrieved: {total_retrieved}")
print(f"Unique observations: {len(observations)}")
print(f"Reviewed observations: {len(reviewed)}")
print(f"Unreviewed observations: {len(unreviewed)}")

if failed_counties:
    print("Failed counties:", ", ".join(failed_counties))

# ============================================================
# DISPLAY OBSERVATIONS
# ============================================================

def display_observations(title, records):

    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

    if not records:
        print("No observations found.")
        return

    for bird in records:

        print("-" * 60)

        print(
            f"Species: "
            f"{bird.get('comName', 'Unknown')}"
        )

        print(
            f"County: "
            f"{bird.get('county', 'Unknown')}"
        )

        print(
            f"Location: "
            f"{bird.get('locName', 'Unknown')}"
        )

        print(
            f"Date: "
            f"{bird.get('obsDt', 'Unknown')}"
        )

        print(
            f"Observer: "
            f"{bird.get('userDisplayName', 'Unknown')}"
        )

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

        else:

            print("Checklist: Unavailable")


display_observations(
    "REVIEWED NOTABLE OBSERVATIONS",
    reviewed
)

display_observations(
    "UNREVIEWED NOTABLE OBSERVATIONS",
    unreviewed
)

# ============================================================
# COMPLETION
# ============================================================

print("\n" + "=" * 60)
print("BIRD ALERT CHECK COMPLETED")
print("=" * 60)

if failed_counties:
    raise RuntimeError(
        "Some county requests failed. "
        "Review the errors above."
    )
