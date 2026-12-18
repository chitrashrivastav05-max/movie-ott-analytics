import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

# ------------------------------------------------------------
# MOVIE & OTT PLATFORM ANALYTICS DASHBOARD
# Note: This project uses simulated sample data for demonstration.
# It does not represent official figures from any OTT company.
# ------------------------------------------------------------

st.set_page_config(
    page_title="Movie & OTT Analytics",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 Movie & OTT Platform Analytics Dashboard")
st.caption(
    "Explore content libraries, audience engagement, ratings and estimated revenue. "
    "Dataset: simulated sample data created for this student project."
)

@st.cache_data
def create_data():
    rng = np.random.default_rng(42)

    titles = [
        "The Last Horizon", "City of Dreams", "Hidden Truth", "Beyond the Stars",
        "The Final Chapter", "Echoes of Time", "The Great Journey", "Silent River",
        "Code Red", "Midnight Mystery", "A New Beginning", "The Lost Kingdom",
        "Chasing Tomorrow", "The Family Secret", "Ocean's Call", "Dark Matter",
        "The Golden Path", "Broken Promises", "Wild Frontier", "Parallel Lives",
        "The Forgotten", "Rising Phoenix", "Love in December", "The Unknown",
        "Shadow Lines", "One More Chance", "The Big Picture", "Summer Stories",
        "Deep Blue", "The Last Signal"
    ]
    platforms = ["Netflix", "Prime Video", "Disney+", "Hulu", "Apple TV+"]
    genres = ["Drama", "Comedy", "Action", "Thriller", "Romance",
              "Documentary", "Science Fiction", "Animation", "Crime"]
    countries = ["India", "United States", "United Kingdom", "South Korea",
                 "Japan", "Canada", "Spain", "Australia", "France", "Germany"]
    languages = ["English", "Hindi", "Korean", "Japanese", "Spanish",
                 "French", "Tamil", "Telugu"]
    content_types = ["Movie", "TV Show"]
    rows = []

    for i in range(600):
        platform = rng.choice(platforms, p=[0.30, 0.25, 0.18, 0.15, 0.12])
        genre = rng.choice(genres)
        content_type = rng.choice(content_types, p=[0.68, 0.32])
        year = int(rng.integers(2012, 2027))
        views = int(max(10000, rng.lognormal(mean=14.1, sigma=0.75)))
        rating = round(float(np.clip(rng.normal(7.0, 1.0), 3.0, 9.8)), 1)
        duration = int(rng.integers(75, 181)) if content_type == "Movie" else int(rng.integers(4, 9))
        episodes = 1 if content_type == "Movie" else int(rng.integers(6, 31))
        hours_watched = round(views * (duration / 60 if content_type == "Movie"
                                       else duration * episodes * 0.65), 0)
        revenue = round(views * float(rng.uniform(0.025, 0.11)), 2)

        rows.append({
            "Title": f"{rng.choice(titles)} {i + 1}",
            "Platform": platform,
            "Genre": genre,
            "Content Type": content_type,
            "Release Year": year,
            "Country": rng.choice(countries),
            "Language": rng.choice(languages),
            "Views": views,
            "Hours Watched": int(hours_watched),
            "Rating": rating,
            "Duration (Minutes)": duration,
            "Episodes": episodes,
            "Estimated Revenue (USD)": revenue
        })

    df = pd.DataFrame(rows)

    # Add a few missing values to demonstrate data cleaning.
    missing_indices = rng.choice(df.index, size=12, replace=False)
    df.loc[missing_indices[:6], "Language"] = np.nan
    df.loc[missing_indices[6:], "Country"] = np.nan
    return df

raw_df = create_data()

# Data cleaning: remove duplicate records and fill missing categories.
df = raw_df.drop_duplicates().copy()
df["Language"] = df["Language"].fillna("Unknown")
df["Country"] = df["Country"].fillna("Unknown")
df = df[
    df["Views"].ge(0)
    & df["Rating"].between(0, 10)
    & df["Release Year"].between(1900, 2026)
].copy()

# ------------------------- SIDEBAR FILTERS -------------------------
st.sidebar.header("🔎 Dashboard Filters")

platform_options = sorted(df["Platform"].unique())
genre_options = sorted(df["Genre"].unique())
country_options = sorted(df["Country"].unique())
type_options = sorted(df["Content Type"].unique())

selected_platforms = st.sidebar.multiselect(
    "Select platform(s)", platform_options, default=platform_options
)
selected_genres = st.sidebar.multiselect(
    "Select genre(s)", genre_options, default=genre_options
)
selected_countries = st.sidebar.multiselect(
    "Select country/countries", country_options, default=country_options
)
selected_types = st.sidebar.multiselect(
    "Select content type", type_options, default=type_options
)
year_min, year_max = int(df["Release Year"].min()), int(df["Release Year"].max())
selected_years = st.sidebar.slider(
    "Release year range", year_min, year_max, (year_min, year_max)
)

filtered = df[
    df["Platform"].isin(selected_platforms)
    & df["Genre"].isin(selected_genres)
    & df["Country"].isin(selected_countries)
    & df["Content Type"].isin(selected_types)
    & df["Release Year"].between(selected_years[0], selected_years[1])
].copy()

if filtered.empty:
    st.warning("No records match the selected filters. Please change one or more filters.")
    st.stop()

# ------------------------- KPI SECTION -------------------------
total_titles = len(filtered)
total_views = filtered["Views"].sum()
avg_rating = filtered["Rating"].mean()
total_hours = filtered["Hours Watched"].sum()
total_revenue = filtered["Estimated Revenue (USD)"].sum()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Titles analysed", f"{total_titles:,}")
k2.metric("Total views", f"{total_views / 1_000_000:.2f}M")
k3.metric("Average rating", f"{avg_rating:.2f} / 10")
k4.metric("Hours watched", f"{total_hours / 1_000_000:.2f}M")
k5.metric("Est. revenue", f"${total_revenue / 1_000_000:.2f}M")

st.divider()

# ------------------------- CHARTS -------------------------
left, right = st.columns(2)

with left:
    st.subheader("1. Content titles by platform")
    platform_counts = (
        filtered.groupby("Platform", as_index=False)
        .agg(Titles=("Title", "count"))
        .sort_values("Titles", ascending=False)
    )
    fig_platform = px.bar(
        platform_counts, x="Platform", y="Titles", color="Platform",
        text="Titles", title="Number of titles on each platform"
    )
    fig_platform.update_layout(showlegend=False, xaxis_title="", yaxis_title="Number of titles")
    st.plotly_chart(fig_platform, use_container_width=True)

with right:
    st.subheader("2. Audience views by genre")
    genre_views = (
        filtered.groupby("Genre", as_index=False)["Views"].sum()
        .sort_values("Views", ascending=False)
    )
    fig_genre = px.pie(
        genre_views, names="Genre", values="Views", hole=0.42,
        title="Share of total views by genre"
    )
    st.plotly_chart(fig_genre, use_container_width=True)

left, right = st.columns(2)

with left:
    st.subheader("3. Content released over time")
    yearly = (
        filtered.groupby("Release Year", as_index=False)
        .agg(Titles=("Title", "count"), Views=("Views", "sum"))
    )
    fig_year = px.line(
        yearly, x="Release Year", y="Titles", markers=True,
        title="Number of titles by release year"
    )
    fig_year.update_layout(xaxis_title="Release year", yaxis_title="Number of titles")
    st.plotly_chart(fig_year, use_container_width=True)

with right:
    st.subheader("4. Average rating by platform")
    ratings = (
        filtered.groupby("Platform", as_index=False)["Rating"].mean()
        .sort_values("Rating", ascending=False)
    )
    fig_rating = px.bar(
        ratings, x="Platform", y="Rating", color="Rating",
        color_continuous_scale="Blues", text_auto=".2f",
        title="Average audience rating (out of 10)"
    )
    fig_rating.update_layout(xaxis_title="", yaxis_title="Average rating", yaxis_range=[0, 10])
    st.plotly_chart(fig_rating, use_container_width=True)

left, right = st.columns(2)

with left:
    st.subheader("5. Views and ratings relationship")
    fig_scatter = px.scatter(
        filtered, x="Rating", y="Views", color="Content Type",
        hover_name="Title", hover_data=["Platform", "Genre", "Release Year"],
        title="Do higher-rated titles receive more views?"
    )
    fig_scatter.update_yaxes(title="Views", tickformat=",.0f")
    st.plotly_chart(fig_scatter, use_container_width=True)

with right:
    st.subheader("6. Top 10 countries by title count")
    country_counts = (
        filtered.groupby("Country", as_index=False)
        .agg(Titles=("Title", "count"))
        .sort_values("Titles", ascending=False)
        .head(10)
    )
    fig_country = px.bar(
        country_counts.sort_values("Titles"), x="Titles", y="Country",
        orientation="h", text="Titles", title="Countries with the most titles"
    )
    fig_country.update_layout(xaxis_title="Number of titles", yaxis_title="")
    st.plotly_chart(fig_country, use_container_width=True)

# ------------------------- AUTOMATIC INSIGHTS -------------------------
st.divider()
st.header("💡 Key Insights")

platform_summary = filtered.groupby("Platform").agg(
    titles=("Title", "count"), views=("Views", "sum"), rating=("Rating", "mean")
)
genre_summary = filtered.groupby("Genre")["Views"].sum()
country_summary = filtered.groupby("Country")["Title"].count()

best_platform = platform_summary["views"].idxmax()
best_genre = genre_summary.idxmax()
best_country = country_summary.idxmax()
highest_rated_platform = platform_summary["rating"].idxmax()

i1, i2, i3 = st.columns(3)
i1.info(
    f"**Most viewed platform:** {best_platform} "
    f"with {platform_summary.loc[best_platform, 'views'] / 1_000_000:.2f} million views."
)
i2.info(
    f"**Most viewed genre:** {best_genre} "
    f"with {genre_summary.loc[best_genre] / 1_000_000:.2f} million views."
)
i3.info(
    f"**Largest content library by country:** {best_country} "
    f"with {country_summary.loc[best_country]} titles."
)
st.success(
    f"**Highest average-rated platform in the current selection:** {highest_rated_platform} "
    f"({platform_summary.loc[highest_rated_platform, 'rating']:.2f}/10)."
)

# ------------------------- DATA TABLE -------------------------
st.divider()
st.header("📋 Explore the Dataset")
st.write("Use the filters in the sidebar to narrow the records shown below.")
display_columns = [
    "Title", "Platform", "Genre", "Content Type", "Release Year",
    "Country", "Language", "Views", "Hours Watched", "Rating",
    "Estimated Revenue (USD)"
]
st.dataframe(
    filtered[display_columns].sort_values("Views", ascending=False),
    use_container_width=True,
    hide_index=True
)

csv_data = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇️ Download filtered data as CSV",
    data=csv_data,
    file_name="movie_ott_filtered_data.csv",
    mime="text/csv"
)

# ------------------------- PROJECT NOTES -------------------------
with st.expander("About the dataset, KPIs and data quality"):
    st.markdown("""
    **Dataset contents:** Each row represents one fictional movie or TV show.
    Fields include platform, genre, content type, release year, country, language,
    views, hours watched, rating, duration, episodes and estimated revenue.

    **KPIs used:**
    - Titles analysed: number of content records after filtering.
    - Total views: sum of views across selected titles.
    - Average rating: mean audience rating on a 10-point scale.
    - Hours watched: sum of estimated viewing hours.
    - Estimated revenue: sum of simulated revenue values in US dollars.

    **Data cleaning:** Duplicate rows are removed, missing country/language values
    are labelled as “Unknown”, and invalid view, rating or year values are excluded.

    **Validation:** KPI totals are calculated directly from the filtered table.
    Grouped charts use the same filtered records, so their totals can be checked
    against the table and KPI values.

    **Limitations:** All records and metrics are simulated for learning purposes.
    Views, watch time and revenue are illustrative, not verified company data.
    """)

st.caption("Student project demo | Built with Python, Streamlit, Pandas, NumPy and Plotly")
