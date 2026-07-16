import argparse

from config import SERPAPI_KEY
from csv_export import HEADER, load_existing_ids, append_rows
from lead_pipeline import find_leads


def main():
    parser = argparse.ArgumentParser(description="Find local businesses with weak Google Business Profiles")
    parser.add_argument("--keyword", required=True, help='e.g. "salon"')
    parser.add_argument("--location", required=True, help='e.g. "Gurugram, Haryana, India"')
    parser.add_argument("--out", default="leads.csv")
    parser.add_argument("--min-reviews", type=int, default=15)
    parser.add_argument("--min-rating", type=float, default=4.0)
    parser.add_argument("--min-score", type=int, default=0, help="Only save leads scoring at or above this (0-100)")
    args = parser.parse_args()

    if not SERPAPI_KEY:
        raise SystemExit("SERPAPI_KEY is not set. Add it to .env")

    print(f"Searching: {args.keyword} in {args.location}")
    leads = find_leads(SERPAPI_KEY, args.keyword, args.location, args.min_reviews, args.min_rating)
    print(f"Found {len(leads)} results")

    seen_ids = load_existing_ids(args.out)
    new_rows = [
        [lead[h] for h in HEADER]
        for lead in leads
        if lead["place_id"] not in seen_ids and lead["lead_score"] >= args.min_score
    ]

    append_rows(args.out, new_rows)
    print(f"Wrote {len(new_rows)} new leads to {args.out}")


if __name__ == "__main__":
    main()
