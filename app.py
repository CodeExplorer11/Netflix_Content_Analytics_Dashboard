import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Netflix Content Analytics Dashboard",
    page_icon="🎬",
    layout="wide"
)

# ---------------- LOAD DATA ----------------
@st.cache_data
def load_data():
    df = pd.read_csv("data/netflix_titles.csv")

    # Basic Cleaning
    df.drop_duplicates(inplace=True)

    df.dropna(subset=["type", "title", "release_year"], inplace=True)

    df["release_year"] = pd.to_numeric(
        df["release_year"],
        errors="coerce"
    )

    df.dropna(subset=["release_year"], inplace=True)

    df["release_year"] = df["release_year"].astype(int)

    # Fill Missing Values
    df["country"] = df["country"].fillna("Unknown")
    df["rating"] = df["rating"].fillna("Not Rated")
    df["director"] = df["director"].fillna("Unknown")

    return df


data = load_data()

# ---------------- SIDEBAR ----------------
st.sidebar.title("🎯 Filters")

# Content Type Filter
selected_type = st.sidebar.multiselect(
    "Content Type",
    options=data["type"].unique(),
    default=data["type"].unique()
)

# Year Filter
selected_year = st.sidebar.slider(
    "Release Year",
    min_value=int(data["release_year"].min()),
    max_value=int(data["release_year"].max()),
    value=(
        int(data["release_year"].min()),
        int(data["release_year"].max())
    )
)

# Country Filter
selected_country = st.sidebar.multiselect(
    "Country",
    options=sorted(data["country"].dropna().unique())
)

# ---------------- FILTER DATA ----------------
filtered = data[
    (data["type"].isin(selected_type)) &
    (data["release_year"].between(
        selected_year[0],
        selected_year[1]
    ))
]

if selected_country:
    filtered = filtered[
        filtered["country"].isin(selected_country)
    ]

# ---------------- TITLE ----------------
st.title("🎬 Netflix Content Analytics Dashboard")

st.markdown("""
Analyze Netflix movies and TV shows using interactive
visualizations and business insights.
""")

# ---------------- KPI CARDS ----------------
total_titles = len(filtered)
total_movies = len(filtered[filtered["type"] == "Movie"])
total_tvshows = len(filtered[filtered["type"] == "TV Show"])
country_list = []

for item in filtered["country"].dropna():
    countries = item.split(", ")
    country_list.extend(countries)

total_countries = len(set(country_list))

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Titles", total_titles)
col2.metric("Movies", total_movies)
col3.metric("TV Shows", total_tvshows)
col4.metric("Countries", total_countries)

st.divider()

# ---------------- DATASET PREVIEW ----------------
st.subheader("📄 Dataset Preview")

st.dataframe(filtered.head(10), width="stretch")

# ---------------- MOVIES VS TV SHOWS ----------------
st.subheader("🎥 Movies vs TV Shows")

if filtered["type"].nunique() > 1:

    fig1 = px.pie(
        filtered,
        names="type",
        title="Distribution by Content Type",
        hole=0.4
    )

    st.plotly_chart(fig1, width="stretch")

else:
    st.warning(
        "Pie chart requires both Movies and TV Shows "
        "to be selected."
    )

# ---------------- CONTENT GROWTH ----------------
st.subheader("📈 Content Growth Over Years")

year_counts = (
    filtered.groupby("release_year")["title"]
    .count()
    .reset_index(name="count")
)

fig2 = px.line(
    year_counts,
    x="release_year",
    y="count",
    markers=True,
    title="Number of Titles Released Per Year"
)

st.plotly_chart(fig2, width="stretch")

# ---------------- TOP COUNTRIES ----------------
st.subheader("🌍 Top Producing Countries")

country_counts = (
    filtered["country"]
    .value_counts()
    .head(10)
    .reset_index()
)

country_counts.columns = ["country", "count"]

fig3 = px.bar(
    country_counts,
    x="country",
    y="count",
    title="Top 10 Countries by Content Count"
)

st.plotly_chart(fig3, width="stretch")

# ---------------- GENRE DISTRIBUTION ----------------
st.subheader("🎭 Genre Distribution")

genres = filtered["listed_in"].dropna().str.split(", ")

genre_list = []

for sublist in genres:
    genre_list.extend(sublist)

genre_series = pd.Series(genre_list)

genre_counts = (
    genre_series.value_counts()
    .head(15)
    .reset_index()
)

genre_counts.columns = ["genre", "count"]

fig4 = px.bar(
    genre_counts,
    x="genre",
    y="count",
    title="Top 15 Genres"
)

st.plotly_chart(fig4, width="stretch")

# ---------------- RATINGS ANALYSIS ----------------
st.subheader("⭐ Ratings Analysis")

rating_counts = (
    filtered["rating"]
    .value_counts()
    .reset_index()
)

rating_counts.columns = ["rating", "count"]

fig5 = px.bar(
    rating_counts,
    x="rating",
    y="count",
    title="Content Ratings Distribution"
)

st.plotly_chart(fig5, width="stretch")

# ---------------- SEARCH FEATURE ----------------
st.subheader("🔍 Search Titles")

search_query = st.text_input(
    "Enter movie or TV show title"
)

if search_query:

    results = filtered[
        filtered["title"].str.contains(
            search_query,
            case=False,
            na=False
        )
    ]

    st.write(f"Found {len(results)} results")

    st.dataframe(
        results[
            [
                "title",
                "type",
                "release_year",
                "rating",
                "country",
                "listed_in"
            ]
        ],
        width="stretch"
    )

# ---------------- BUSINESS INSIGHTS ----------------
st.subheader("📌 Key Insights")

top_genre = genre_counts.iloc[0]["genre"]
top_country = country_counts.iloc[0]["country"]

st.markdown(f"""
- **Movies dominate** Netflix content compared to TV Shows.
- **{top_country}** produces the highest amount of Netflix content.
- **{top_genre}** is the most popular genre on Netflix.
- Netflix content production increased rapidly after 2015.
""")

# ---------------- FOOTER ----------------
st.divider()

st.markdown("""
### 👨‍💻 Project Developed By
**Vidhi Singh**

Built using Python, Pandas, Plotly, and Streamlit.
""")