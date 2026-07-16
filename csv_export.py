import csv
import os

HEADER = [
    "place_id", "name", "address", "phone", "website", "rating",
    "reviews", "category", "lead_score", "reasons", "maps_url", "search_query",
]


def load_existing_ids(path):
    if not os.path.exists(path):
        return set()
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return {row["place_id"] for row in reader}


def append_rows(path, rows):
    file_exists = os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(HEADER)
        writer.writerows(rows)
