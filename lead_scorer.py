def score_lead(place, min_reviews=15, min_rating=4.0):
    reasons = []

    if not place.get("websiteUri"):
        reasons.append("No website listed")

    review_count = place.get("userRatingCount", 0)
    if review_count < min_reviews:
        reasons.append(f"Low review count ({review_count})")

    rating = place.get("rating")
    if rating is None:
        reasons.append("No rating")
    elif rating < min_rating:
        reasons.append(f"Low rating ({rating})")

    if not place.get("regularOpeningHours"):
        reasons.append("No hours listed")

    score = round(len(reasons) / 4 * 100)
    return score, reasons
