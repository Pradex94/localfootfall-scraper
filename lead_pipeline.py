from serpapi_client import search_places
from lead_scorer import score_lead


def build_lead(place, query, score, reasons):
    primary_type = place.get("primaryTypeDisplayName")
    category = primary_type.get("text", "") if isinstance(primary_type, dict) else ""
    return {
        "place_id": place.get("id", ""),
        "name": place.get("displayName", {}).get("text", ""),
        "address": place.get("formattedAddress", ""),
        "phone": place.get("nationalPhoneNumber", ""),
        "website": place.get("websiteUri", ""),
        "rating": place.get("rating", ""),
        "reviews": place.get("userRatingCount", ""),
        "category": category,
        "lead_score": score,
        "reasons": "; ".join(reasons),
        "maps_url": place.get("googleMapsUri", ""),
        "search_query": query,
    }


def find_leads(api_key, keyword, location, min_reviews=15, min_rating=4.0):
    query = f"{keyword} in {location}"
    places = search_places(api_key, query)
    leads = []
    for place in places:
        score, reasons = score_lead(place, min_reviews, min_rating)
        leads.append(build_lead(place, query, score, reasons))
    return leads
