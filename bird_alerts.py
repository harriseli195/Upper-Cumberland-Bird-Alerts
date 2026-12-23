
import os
import requests
from collections import Counter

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

LOOKBACK_DAYS = 7

observations = {}
county_totals = Counter()
failed_counties = []

session = requests.Session()
session.headers.update(HEADERS)

print("=" * 65)
print("UPPER CUMBERLAND BIRD ALERT SYSTEM")
print("Official eBird Notable Observation Feed")
print("=" * 65)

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
        "detail": "full",
        "maxResults": 10000
    }

    try:

        response = session.get(
            url,
            params=params,
            timeout=45
        )

        response.raise_for_status()

        records = response.json()

        if not isinstance(records, list):
            raise ValueError("Unexpected API response format")

        county_totals[county] = len(records)

        print(
            f"{county}: {len(records)} notable observations"
        )

        for bird in records:

            checklist_id = bird.get("subID")
            species_code = bird.get("speciesCode")
            observation_date = bird.get("obsDt")
            location_id = bird.get("locId")

            key = (
                checklist_id,
                species_code,
                observation_date,
                location_id
            )

            if key not in observations:

                bird["county"] = county
                observations[key] = bird

    except (requests.RequestException, ValueError) as error:

        failed_counties.append(county)

        print(
            f"ERROR retrieving {county}: {error}"
        )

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

reviewed.sort(
    key=lambda bird: bird.get("obsDt", ""),
    reverse=True
)

unreviewed.sort(
    key=lambda bird: bird.get("obsDt", ""),
    reverse=True
)

all_observations = reviewed + unreviewed

# ============================================================
# REGIONAL SUMMARY
# ============================================================

print("\n" + "=" * 65)
print("REGIONAL SUMMARY")
print("=" * 65)

print(f"Counties requested: {len(COUNTIES)}")
print(f"Counties successful: {len(COUNTIES) - len(failed_counties)}")
print(f"Counties failed: {len(failed_counties)}")
print(f"Reporting window: {LOOKBACK_DAYS} days")

print(
    f"Total records retrieved: "
    f"{sum(county_totals.values())}"
)

print(
    f"Unique observations: "
    f"{len(observations)}"
)

print(
    f"Reviewed observations: "
    f"{len(reviewed)}"
)

print(
    f"Unreviewed observations: "
    f"{len(unreviewed)}"
)

print("\nOBSERVATIONS BY COUNTY")
print("-" * 65)

for county in COUNTIES:

    print(
        f"{county}: "
        f"{county_totals[county]} observations"
    )

if failed_counties:

    print("\nFAILED COUNTIES:")
    print(", ".join(failed_counties))

# ============================================================
# DISPLAY OBSERVATIONS
# ============================================================

def display_observations(title, records):

    print("\n" + "=" * 65)
    print(title)
    print("=" * 65)

    if not records:

        print("No observations found.")
        return

    for bird in records:

        print("\n" + "-" * 65)

        print(
            f"Species: {bird.get('comName', 'Unknown')}"
        )

        print(
            f"Scientific name: "
            f"{bird.get('sciName', 'Unknown')}"
        )

        print(
            f"County: {bird.get('county', 'Unknown')}"
        )

        print(
            f"Location: {bird.get('locName', 'Unknown')}"
        )

        print(
            f"Date: {bird.get('obsDt', 'Unknown')}"
        )

        print(
            f"Count: {bird.get('howMany', 'Not specified')}"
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
                f"Checklist: "
                f"https://ebird.org/checklist/{checklist}"
            )

        else:

            print("Checklist: Unavailable")

        if bird.get("lat") is not None and bird.get("lng") is not None:

            print(
                f"Coordinates: "
                f"{bird['lat']}, {bird['lng']}"
            )

# ============================================================
# DISPLAY REVIEWED AND UNREVIEWED OBSERVATIONS
# ============================================================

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

print("\n" + "=" * 65)
print("BIRD ALERT CHECK COMPLETED")
print("=" * 65)

print(
    f"Total unique observations: {len(observations)}"
)

if failed_counties:

    raise RuntimeError(
        "Some county requests failed. "
        "Review the errors above."
    )
