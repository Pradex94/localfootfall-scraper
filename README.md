# LocalFootfall — Google Maps Lead Finder

Finds local businesses with weak Google Business Profiles (no website, low
reviews, low rating, missing hours) so they can be pitched as leads. Uses
[SerpApi](https://serpapi.com/)'s Google Maps engine as the data source.

## Setup

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your SerpApi key:

```
SERPAPI_KEY=your_serpapi_key_here
```

## Usage

### Web UI

```
streamlit run app.py
```

Opens a form at `http://localhost:8501` — enter a business type and
location, review results in a sortable table, download as CSV or append
to a file (duplicates are skipped automatically).

### CLI

```
python main.py --keyword salon --location "Gurugram, Haryana, India" --out leads.csv
```

Options: `--min-reviews`, `--min-rating`, `--min-score` (0-100, only save
leads scoring at or above this).

## How lead scoring works

Each business is scored 0-100 based on how many of these signals it hits:
no website, review count below threshold, rating below threshold or
missing, no listed opening hours. More signals hit = higher score = more
likely to need help with their Google Business Profile.
