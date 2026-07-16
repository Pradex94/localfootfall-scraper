import requests

SEARCH_URL = "https://serpapi.com/search.json"
PAGE_SIZE = 20
MAX_PAGES = 3


def _normalize(result):
    return {
        "id": result.get("place_id") or result.get("data_id", ""),
        "displayName": {"text": result.get("title", "")},
        "formattedAddress": result.get("address", ""),
        "rating": result.get("rating"),
        "userRatingCount": result.get("reviews", 0) or 0,
        "websiteUri": result.get("website", ""),
        "nationalPhoneNumber": result.get("phone", ""),
        "regularOpeningHours": result.get("hours") or result.get("operating_hours"),
        "primaryTypeDisplayName": {"text": result.get("type", "")},
        "googleMapsUri": (
            f"https://www.google.com/maps/place/?q=place_id:{result.get('place_id')}"
            if result.get("place_id") else ""
        ),
    }


def search_places(api_key, query, gl="in", hl="en", max_pages=MAX_PAGES):
    results = []
    start = 0
    for _ in range(max_pages):
        params = {
            "engine": "google_maps",
            "q": query,
            "type": "search",
            "start": start,
            "gl": gl,
            "hl": hl,
            "api_key": api_key,
        }
        resp = requests.get(SEARCH_URL, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        if "error" in data:
            raise RuntimeError(f"SerpApi error: {data['error']}")
        local_results = data.get("local_results", [])
        if not local_results:
            break
        results.extend(_normalize(r) for r in local_results)
        start += PAGE_SIZE
    return results
