import time
import requests

SEARCH_URL = "https://places.googleapis.com/v1/places:searchText"

FIELD_MASK = ",".join([
    "places.id",
    "places.displayName",
    "places.formattedAddress",
    "places.rating",
    "places.userRatingCount",
    "places.websiteUri",
    "places.nationalPhoneNumber",
    "places.regularOpeningHours",
    "places.businessStatus",
    "places.primaryTypeDisplayName",
    "places.googleMapsUri",
])

PAGE_DELAY_SECONDS = 2
MAX_PAGES = 3
PAGE_SIZE = 20


def search_places(api_key, text_query, max_pages=MAX_PAGES):
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": api_key,
        "X-Goog-FieldMask": FIELD_MASK,
    }
    results = []
    page_token = None
    for _ in range(max_pages):
        body = {"textQuery": text_query, "pageSize": PAGE_SIZE}
        if page_token:
            body["pageToken"] = page_token
        resp = requests.post(SEARCH_URL, headers=headers, json=body, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        results.extend(data.get("places", []))
        page_token = data.get("nextPageToken")
        if not page_token:
            break
        time.sleep(PAGE_DELAY_SECONDS)
    return results
