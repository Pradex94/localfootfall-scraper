from pathlib import Path

import pandas as pd
import streamlit as st

from config import SERPAPI_KEY
from csv_export import HEADER, load_existing_ids, append_rows
from lead_pipeline import find_leads

st.set_page_config(page_title="LocalFootfall — Lead Finder", page_icon="📍", layout="wide")

css_path = Path(__file__).parent / "assets" / "style.css"
st.markdown(f"<style>{css_path.read_text()}</style>", unsafe_allow_html=True)

st.markdown('<div class="hero-badge">LocalFootfall</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-title">Google Maps Lead Finder</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-subtitle">Find local businesses with weak Google Business Profiles, ready to be pitched.</div>',
    unsafe_allow_html=True,
)

with st.container(border=True):
    col1, col2 = st.columns(2)
    keyword = col1.text_input("Business type", placeholder="e.g. salon")
    location = col2.text_input("Location", placeholder="e.g. Gurugram, Haryana, India")

    col3, col4, col5 = st.columns(3)
    min_reviews = col3.number_input("Min reviews threshold", min_value=0, value=15)
    min_rating = col4.number_input("Min rating threshold", min_value=0.0, max_value=5.0, value=4.0, step=0.1)
    min_score = col5.slider("Only show leads scoring at least", 0, 100, 0, step=25)

    submitted = st.button("Find Leads", type="primary", use_container_width=True)

if submitted:
    if not SERPAPI_KEY:
        st.error("SERPAPI_KEY is not set. Add it to .env")
    elif not keyword or not location:
        st.warning("Enter both a business type and a location.")
    else:
        with st.spinner(f"Searching for {keyword} in {location}..."):
            try:
                st.session_state["leads"] = find_leads(SERPAPI_KEY, keyword, location, min_reviews, min_rating)
            except Exception as e:
                st.error(f"Search failed: {e}")
                st.session_state["leads"] = []

if "leads" in st.session_state:
    df = pd.DataFrame(st.session_state["leads"], columns=HEADER)
    filtered = df[df["lead_score"] >= min_score] if len(df) else df
    filtered = filtered.sort_values("lead_score", ascending=False)

    ratings = pd.to_numeric(df["rating"], errors="coerce") if len(df) else pd.Series(dtype=float)

    st.write("")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Found", len(df))
    m2.metric("High-Quality Leads", int((df["lead_score"] >= 50).sum()) if len(df) else 0)
    m3.metric("Missing Website", int((df["website"] == "").sum()) if len(df) else 0)
    m4.metric("Avg Rating", f"{ratings.mean():.1f}" if ratings.notna().any() else "—")

    st.write("")
    with st.container(border=True):
        st.markdown(f"**{len(filtered)}** leads match your filters")
        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True,
            column_order=[
                "name", "category", "lead_score", "reasons", "rating",
                "reviews", "phone", "website", "address", "maps_url",
            ],
            column_config={
                "name": st.column_config.TextColumn("Business Name", width="medium"),
                "category": st.column_config.TextColumn("Category"),
                "lead_score": st.column_config.ProgressColumn("Lead Score", min_value=0, max_value=100, format="%d"),
                "reasons": st.column_config.TextColumn("Why it's a lead", width="large"),
                "rating": st.column_config.NumberColumn("Rating", format="%.1f ⭐"),
                "reviews": st.column_config.NumberColumn("Reviews"),
                "phone": st.column_config.TextColumn("Phone"),
                "website": st.column_config.LinkColumn("Website", display_text="Visit"),
                "address": st.column_config.TextColumn("Address", width="large"),
                "maps_url": st.column_config.LinkColumn("Maps", display_text="Open"),
            },
        )

        col_dl, col_save = st.columns([1, 2])
        csv_bytes = filtered.to_csv(index=False).encode("utf-8")
        col_dl.download_button("Download CSV", csv_bytes, file_name="leads.csv", mime="text/csv", use_container_width=True)

        save_path = col_save.text_input("Append to file", value="leads.csv", label_visibility="collapsed", placeholder="leads.csv")
        if st.button("Save to file (skips duplicates)"):
            existing_ids = load_existing_ids(save_path)
            new_rows = [
                [row[h] for h in HEADER]
                for row in filtered.to_dict("records")
                if row["place_id"] not in existing_ids
            ]
            append_rows(save_path, new_rows)
            st.success(f"Added {len(new_rows)} new leads to {save_path}")
