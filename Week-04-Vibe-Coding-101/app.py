from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st


DATA = Path(__file__).parent / "data" / "movie_ratings.csv"


@st.cache_data
def load_ratings():
    ratings = pd.read_csv(DATA, usecols=["movie_id", "rating", "title", "year", "genres"])
    ratings["year"] = pd.to_numeric(ratings["year"], errors="coerce")
    ratings["rating"] = pd.to_numeric(ratings["rating"], errors="coerce")
    return ratings.dropna(subset=["movie_id", "rating", "title", "genres"])


st.set_page_config(page_title="MovieLens | The Rating Room", page_icon="🎬", layout="wide")
st.markdown("""
<style>
  .stApp { background: radial-gradient(circle at 88% 0%, #203a50 0, #0e1827 38%, #0a1220 100%); }
  .block-container { max-width: 1400px; padding-top: 2rem; padding-bottom: 4rem; }
  [data-testid="stSidebar"] { background: #111f30; border-right: 1px solid #2b4155; }
  h1, h2, h3 { color: #f4f5ef; letter-spacing: -0.025em; }
  h3 { border-left: 4px solid #f4ae5a; padding-left: .75rem; }
  .hero { padding: 1.7rem 2rem; border: 1px solid #38516a; border-radius: 18px;
          background: linear-gradient(110deg, #233b55, #152438 62%, #1b3540); margin-bottom: 1.4rem; }
  .eyebrow { color: #f4ae5a; font-size: .85rem; font-weight: 700; letter-spacing: .16em; }
  .hero h1 { font-size: clamp(2.2rem, 4vw, 4rem); margin: .2rem 0 .4rem; }
  .hero p { color: #bfd0dc; font-size: 1.05rem; margin: 0; }
  [data-testid="stMetric"] { background: #192b3e; border: 1px solid #34506a;
                           border-radius: 14px; padding: 1rem 1.2rem; }
  [data-testid="stMetricValue"] { color: #f4ae5a; }
</style>
<div class="hero"><div class="eyebrow">MOVIELENS • THE RATING ROOM</div>
<h1>What makes a movie click?</h1>
<p>Explore 100,000 ratings across genres, release years, and audience favorites.</p></div>
""", unsafe_allow_html=True)

ratings = load_ratings()
min_year, max_year = int(ratings.year.min()), int(ratings.year.max())
with st.sidebar:
    st.header("Explore the data")
    year_range = st.slider("Movie release years", min_year, max_year, (min_year, max_year))
    floor = st.selectbox("Minimum ratings for top movies", [50, 150])
    st.caption("The year filter updates every chart. Switch the rating floor to see how the top five changes.")

full_year_range = year_range == (min_year, max_year)
in_year_range = ratings.year.between(*year_range)
filtered = ratings[in_year_range | (ratings.year.isna() if full_year_range else False)].copy()
metrics = st.columns(3)
metrics[0].metric("Ratings in view", f"{len(filtered):,}")
metrics[1].metric("Movies rated", f"{filtered.movie_id.nunique():,}")
metrics[2].metric("Average rating", f"{filtered.rating.mean():.2f} / 5" if not filtered.empty else "—")
st.caption("Movies with unknown release years appear only when the full year range is selected.")

left, right = st.columns(2)

with left:
    st.subheader("01  The genre mix")
    movies = filtered.drop_duplicates("movie_id")[["movie_id", "genres"]].copy()
    movies["genre"] = movies.genres.str.split("|")
    movie_genres = movies.explode("genre")
    genre_counts = movie_genres.groupby("genre", as_index=False).movie_id.nunique()
    genre_counts.columns = ["Genre", "Movies"]
    st.caption("How many rated movies belong to each genre? Multi-genre movies count once in each genre.")
    st.altair_chart(
        alt.Chart(genre_counts).mark_bar(cornerRadiusEnd=5).encode(
            x=alt.X("Movies:Q", title="Rated movies"),
            y=alt.Y("Genre:N", sort="-x"),
            color=alt.Color("Movies:Q", scale=alt.Scale(range=["#267f91", "#5fe0c0"]), legend=None),
            tooltip=["Genre", "Movies"],
        ).properties(height=460),
        width="stretch",
    )

with right:
    st.subheader("02  Genre satisfaction")
    genre_ratings = filtered[["rating", "genres"]].copy()
    genre_ratings["Genre"] = genre_ratings.genres.str.split("|")
    genre_ratings = genre_ratings.explode("Genre")
    satisfaction = genre_ratings.groupby("Genre", as_index=False).agg(
        **{"Average rating": ("rating", "mean"), "Ratings": ("rating", "size")}
    )
    st.caption("Mean rating by genre. Each rating contributes to every genre listed for that movie.")
    st.altair_chart(
        alt.Chart(satisfaction).mark_bar(cornerRadiusEnd=5).encode(
            x=alt.X("Average rating:Q", scale=alt.Scale(domain=[0, 5])),
            y=alt.Y("Genre:N", sort="-x"),
            color=alt.Color("Average rating:Q", scale=alt.Scale(domain=[2.5, 4.5], range=["#ef7770", "#f4c06b", "#65d6aa"]), legend=None),
            tooltip=["Genre", alt.Tooltip("Average rating:Q", format=".2f"), "Ratings"],
        ).properties(height=460),
        width="stretch",
    )

st.divider()
st.subheader("03  Ratings through release years")
yearly = (
    filtered.dropna(subset=["year"])
    .groupby("year", as_index=False)
    .agg(**{"Average rating": ("rating", "mean"), "Ratings": ("rating", "size")})
)
yearly["Release year"] = yearly.year.astype(int)
st.caption("How did mean ratings change by the year a movie was released?")
st.altair_chart(
    alt.Chart(yearly).mark_line(point=alt.OverlayMarkDef(color="#f4ae5a", size=55), color="#65d6c2", strokeWidth=3).encode(
        x=alt.X("Release year:Q", scale=alt.Scale(zero=False)),
        y=alt.Y("Average rating:Q", scale=alt.Scale(domain=[0, 5])),
        tooltip=["Release year", alt.Tooltip("Average rating:Q", format=".2f"), "Ratings"],
    ).properties(height=300),
    width="stretch",
)

st.divider()
st.subheader(f"04  Audience favorites · {floor}+ ratings")
ranked = filtered.groupby("movie_id", as_index=False).agg(
    Title=("title", "first"),
    **{"Average rating": ("rating", "mean"), "Ratings": ("rating", "size")},
)
top = ranked[ranked.Ratings >= floor].sort_values(
    ["Average rating", "Ratings", "Title", "movie_id"],
    ascending=[False, False, True, True],
).head(5)
if top.empty:
    st.info(f"No movies have at least {floor} ratings in this release-year range.")
else:
    st.altair_chart(
        alt.Chart(top).mark_bar(color="#f4ae5a", cornerRadiusEnd=6).encode(
            x=alt.X("Average rating:Q", scale=alt.Scale(domain=[0, 5])),
            y=alt.Y("Title:N", sort="-x", title=None),
            tooltip=["Title", alt.Tooltip("Average rating:Q", format=".2f"), "Ratings"],
        ).properties(height=260),
        width="stretch",
    )
    st.dataframe(
        top[["Title", "Average rating", "Ratings"]].style.format({"Average rating": "{:.2f}"}),
        hide_index=True,
        width="stretch",
    )
    st.caption("Ranked by mean rating, then rating count and title to break ties.")
