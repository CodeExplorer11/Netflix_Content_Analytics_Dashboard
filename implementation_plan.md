# Netflix Content Analytics Dashboard

## Goal Description

Create an interactive data analytics dashboard using **Python** and **Streamlit** to explore Netflix movies and TV shows data. The dashboard will provide insights such as distribution of movies vs TV shows, content growth over years, top genres, country‑wise production, rating analysis, and allow users to filter and search the dataset.

## User Review Required

> [!IMPORTANT]
> Review the overall structure and proposed visualizations. Confirm if any additional sections or specific charts are required before proceeding.

## Open Questions

> [!WARNING]
> - Do you have a preferred color theme or branding style for the dashboard?
> - Should the dashboard be deployed locally only, or do you plan to host it on Streamlit Cloud or another platform?
> - Any specific performance considerations for large datasets (e.g., caching, pagination)?

## Proposed Changes

---
### Project Scaffold

- **[NEW]** `requirements.txt` – list of Python dependencies.
- **[NEW]** `app.py` – main Streamlit application file.
- **[NEW]** `data/netflix_titles.csv` – placeholder for the dataset (user will add the actual CSV).
- **[NEW]** `visuals/` – directory for saved figures (optional).
- **[NEW]** `README.md` – project documentation (already exists, will be updated).

---
### `requirements.txt`

```
streamlit
pandas
numpy
matplotlib
seaborn
plotly
```

---
### `app.py` Overview

```python
import streamlit as st
import pandas as pd
import plotly.express as px
import seaborn as sns
import matplotlib.pyplot as plt

st.set_page_config(page_title="Netflix Content Analytics", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv("data/netflix_titles.csv")
    # Basic cleaning
    df.dropna(subset=["type", "title", "release_year"], inplace=True)
    return df

data = load_data()

# Sidebar filters
st.sidebar.header("Filters")
selected_type = st.sidebar.multiselect("Content Type", options=data["type"].unique(), default=data["type"].unique())
selected_year = st.sidebar.slider("Release Year", int(data["release_year"].min()), int(data["release_year"].max()), (int(data["release_year"].min()), int(data["release_year"].max())))
selected_country = st.sidebar.multiselect("Country", options=data["country"].dropna().unique())

filtered = data[(data["type"].isin(selected_type)) &
               (data["release_year"].between(selected_year[0], selected_year[1]))]
if selected_country:
    filtered = filtered[filtered["country"].isin(selected_country)]

st.title("Netflix Content Analytics Dashboard")

# Dataset preview
st.subheader("Dataset Preview")
st.dataframe(filtered.head())

# Movies vs TV Shows
st.subheader("Movies vs TV Shows")
fig1 = px.pie(filtered, names="type", title="Distribution by Type")
st.plotly_chart(fig1, use_container_width=True)

# Content Growth Over Years
st.subheader("Content Growth Over Years")
year_counts = filtered.groupby("release_year")["title"].count().reset_index(name="count")
fig2 = px.line(year_counts, x="release_year", y="count", title="Number of Titles per Year")
st.plotly_chart(fig2, use_container_width=True)

# Top Producing Countries
st.subheader("Top Producing Countries")
if "country" in filtered.columns:
    country_counts = filtered["country"].value_counts().reset_index()
    country_counts.columns = ["country", "count"]
    fig3 = px.bar(country_counts.head(10), x="country", y="count", title="Top 10 Countries by Content Count")
    st.plotly_chart(fig3, use_container_width=True)

# Genre Distribution
st.subheader("Genre Distribution")
if "listed_in" in filtered.columns:
    # explode genres
    genres = filtered["listed_in"].str.split(", ")
    genre_series = pd.Series([g for sublist in genres for g in sublist])
    genre_counts = genre_series.value_counts().reset_index()
    genre_counts.columns = ["genre", "count"]
    fig4 = px.bar(genre_counts.head(15), x="genre", y="count", title="Top Genres")
    st.plotly_chart(fig4, use_container_width=True)

# Ratings Analysis
st.subheader("Ratings Analysis")
if "rating" in filtered.columns:
    rating_counts = filtered["rating"].value_counts().reset_index()
    rating_counts.columns = ["rating", "count"]
    fig5 = px.bar(rating_counts, x="rating", y="count", title="Ratings Distribution")
    st.plotly_chart(fig5, use_container_width=True)

# Search functionality
st.subheader("Search Titles")
search_query = st.text_input("Enter title keywords")
if search_query:
    results = filtered[filtered["title"].str.contains(search_query, case=False, na=False)]
    st.write(f"Found {len(results)} results")
    st.dataframe(results[['title','type','release_year','rating','listed_in']])
```

---
### Additional Files

- **`README.md`** – update with installation instructions, usage, and screenshots placeholder.
- **`visuals/`** – optional folder to store static images generated for documentation.

---
## Verification Plan

### Automated Tests
- Run `streamlit run app.py` locally and verify each section loads without errors.
- Check that sidebar filters correctly update visualizations.
- Ensure the app works with a subset of the dataset (e.g., first 500 rows) for quick testing.

### Manual Verification
- User will load the actual `netflix_titles.csv` file.
- Verify that charts reflect the data accurately (counts, distributions).
- Confirm interactivity (filters, search) works as intended.
- Review UI aesthetics and request any style adjustments.
```
