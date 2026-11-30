from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BOLLYWOOD_DIR = PROJECT_ROOT / "data" / "bollywood"

# 25 iconic Bollywood / Indian Cinema titles:
# - First 5 enrich under-rated existing MovieLens ml-latest-small IDs
# - Remaining 20 extend the catalogue with new IDs 200001..200020
BOLLYWOOD_TITLES = [
    {"movieId": 73881, "title": "3 Idiots (2009)", "genres": "Comedy|Drama|Romance", "imdbId": "1187043", "tmdbId": 20453, "target_mean": 4.28, "n_ratings": 85, "tags": ["college", "friendship", "engineering", "inspiring", "Aamir Khan"]},
    {"movieId": 6776, "title": "Lagaan: Once Upon a Time in India (2001)", "genres": "Comedy|Drama|Musical|Romance", "imdbId": "0169102", "tmdbId": 19666, "target_mean": 4.08, "n_ratings": 62, "tags": ["cricket", "historical", "period drama", "Aamir Khan", "music"]},
    {"movieId": 57183, "title": "Like Stars on Earth (Taare Zameen Par) (2007)", "genres": "Drama", "imdbId": "0986264", "tmdbId": 7508, "target_mean": 4.18, "n_ratings": 58, "tags": ["emotional", "school", "dyslexia", "heartwarming", "inspiring"]},
    {"movieId": 120138, "title": "PK (2014)", "genres": "Comedy|Drama|Fantasy|Mystery|Romance", "imdbId": "2338151", "tmdbId": 297222, "target_mean": 3.96, "n_ratings": 64, "tags": ["satire", "sci-fi comedy", "social commentary", "Rajkumar Hirani"]},
    {"movieId": 171751, "title": "Munna Bhai M.B.B.S. (2003)", "genres": "Comedy|Drama", "imdbId": "0374887", "tmdbId": 21712, "target_mean": 4.04, "n_ratings": 54, "tags": ["comedy", "heartwarming", "medical", "feel-good"]},
    {"movieId": 200001, "title": "Dangal (2016)", "genres": "Action|Drama", "imdbId": "5074352", "tmdbId": 360814, "target_mean": 4.24, "n_ratings": 78, "tags": ["wrestling", "sports drama", "biographical", "inspiring", "Aamir Khan"]},
    {"movieId": 200002, "title": "Dilwale Dulhania Le Jayenge (1995)", "genres": "Comedy|Drama|Musical|Romance", "imdbId": "0112870", "tmdbId": 19404, "target_mean": 4.06, "n_ratings": 74, "tags": ["classic romance", "Shah Rukh Khan", "musical", "cult classic"]},
    {"movieId": 200003, "title": "Sholay (1975)", "genres": "Action|Adventure|Comedy|Drama", "imdbId": "0073707", "tmdbId": 14138, "target_mean": 4.14, "n_ratings": 68, "tags": ["curry western", "classic", "friendship", "cult classic"]},
    {"movieId": 200004, "title": "Zindagi Na Milegi Dobara (2011)", "genres": "Adventure|Comedy|Drama|Romance", "imdbId": "1562872", "tmdbId": 63574, "target_mean": 4.09, "n_ratings": 72, "tags": ["road trip", "friendship", "Spain", "feel-good", "coming-of-age"]},
    {"movieId": 200005, "title": "Andhadhun (2018)", "genres": "Crime|Mystery|Thriller", "imdbId": "8108198", "tmdbId": 534780, "target_mean": 4.22, "n_ratings": 66, "tags": ["dark comedy", "twist ending", "thriller", "piano", "suspense"]},
    {"movieId": 200006, "title": "Gangs of Wasseypur (2012)", "genres": "Action|Comedy|Crime|Drama|Thriller", "imdbId": "1954470", "tmdbId": 117691, "target_mean": 4.16, "n_ratings": 60, "tags": ["crime saga", "Anurag Kashyap", "gritty", "revenge", "dark humor"]},
    {"movieId": 200007, "title": "Swades (2004)", "genres": "Drama", "imdbId": "0367110", "tmdbId": 14164, "target_mean": 4.15, "n_ratings": 52, "tags": ["NASA", "homeland", "inspiring", "Shah Rukh Khan", "social drama"]},
    {"movieId": 200008, "title": "Rang De Basanti (2006)", "genres": "Comedy|Crime|Drama", "imdbId": "0405508", "tmdbId": 14174, "target_mean": 4.11, "n_ratings": 56, "tags": ["youth", "patriotism", "A.R. Rahman", "college", "rebellion"]},
    {"movieId": 200009, "title": "Queen (2014)", "genres": "Adventure|Comedy|Drama", "imdbId": "3322420", "tmdbId": 247228, "target_mean": 3.98, "n_ratings": 48, "tags": ["solo travel", "empowerment", "Paris", "feel-good"]},
    {"movieId": 200010, "title": "Barfi! (2012)", "genres": "Comedy|Drama|Romance", "imdbId": "2082197", "tmdbId": 127501, "target_mean": 3.95, "n_ratings": 46, "tags": ["visual storytelling", "whimsical", "romance", "Ranbir Kapoor"]},
    {"movieId": 200011, "title": "Chak De! India (2007)", "genres": "Drama", "imdbId": "0871510", "tmdbId": 14166, "target_mean": 4.02, "n_ratings": 50, "tags": ["hockey", "sports", "teamwork", "inspiring", "Shah Rukh Khan"]},
    {"movieId": 200012, "title": "Kahaani (2012)", "genres": "Mystery|Thriller", "imdbId": "1821480", "tmdbId": 93828, "target_mean": 4.05, "n_ratings": 52, "tags": ["Kolkata", "mystery", "twist ending", "female lead", "suspense"]},
    {"movieId": 200013, "title": "Drishyam (2015)", "genres": "Crime|Drama|Mystery|Thriller", "imdbId": "4430212", "tmdbId": 348668, "target_mean": 4.07, "n_ratings": 55, "tags": ["alibi", "clever plot", "family thriller", "suspense"]},
    {"movieId": 200014, "title": "Dil Chahta Hai (2001)", "genres": "Comedy|Drama|Romance", "imdbId": "0292490", "tmdbId": 4251, "target_mean": 4.01, "n_ratings": 51, "tags": ["friendship", "Goa", "coming-of-age", "modern classic"]},
    {"movieId": 200015, "title": "Rockstar (2011)", "genres": "Drama|Musical|Romance", "imdbId": "1839596", "tmdbId": 78226, "target_mean": 3.82, "n_ratings": 44, "tags": ["A.R. Rahman", "music", "passion", "heartbreak"]},
    {"movieId": 200016, "title": "Bajrangi Bhaijaan (2015)", "genres": "Adventure|Comedy|Drama", "imdbId": "3863552", "tmdbId": 348892, "target_mean": 3.91, "n_ratings": 47, "tags": ["emotional", "cross-border", "heartwarming", "family"]},
    {"movieId": 200017, "title": "My Name Is Khan (2010)", "genres": "Drama|Romance", "imdbId": "1188996", "tmdbId": 26022, "target_mean": 3.84, "n_ratings": 45, "tags": ["drama", "social message", "emotional", "Shah Rukh Khan"]},
    {"movieId": 200018, "title": "Tumbbad (2018)", "genres": "Drama|Fantasy|Horror|Thriller", "imdbId": "8239946", "tmdbId": 538858, "target_mean": 4.17, "n_ratings": 49, "tags": ["folk horror", "cinematography", "atmospheric", "greed", "mythology"]},
    {"movieId": 200019, "title": "Devdas (2002)", "genres": "Drama|Musical|Romance", "imdbId": "0238936", "tmdbId": 14231, "target_mean": 3.68, "n_ratings": 42, "tags": ["tragedy", "grand sets", "musical", "classic novel"]},
    {"movieId": 200020, "title": "Jab We Met (2007)", "genres": "Comedy|Drama|Romance", "imdbId": "1093370", "tmdbId": 14193, "target_mean": 3.88, "n_ratings": 46, "tags": ["rom-com", "train journey", "feel-good", "dialogue"]},
]


def build_bollywood_extension() -> None:
    BOLLYWOOD_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)

    movies_rows = []
    links_rows = []
    ratings_rows = []
    tags_rows = []

    # Sample across existing MovieLens user IDs 1..610 so collaborative patterns connect
    # Bollywood titles naturally with Hollywood/Global tastes in the shared matrix.
    base_ts = 1525000000

    for idx, entry in enumerate(BOLLYWOOD_TITLES):
        mid = int(entry["movieId"])
        if mid >= 200000:
            movies_rows.append({
                "movieId": mid,
                "title": entry["title"],
                "genres": entry["genres"],
            })
            links_rows.append({
                "movieId": mid,
                "imdbId": entry["imdbId"],
                "tmdbId": entry["tmdbId"],
            })

        # Select deterministic reviewer subset from MovieLens user pool (preferring genre-aligned bands)
        n_r = int(entry["n_ratings"])
        genres = entry["genres"]
        if "Crime" in genres or "Thriller" in genres or "Horror" in genres:
            pool = np.arange(1, 320)
        elif "Musical" in genres or "Romance" in genres:
            pool = np.arange(200, 560)
        else:
            pool = np.arange(100, 611)

        chosen_users = rng.choice(pool, size=n_r, replace=False)
        raw_scores = rng.normal(loc=float(entry["target_mean"]), scale=0.72, size=n_r)
        # Round to MovieLens 0.5-star increments and clip cleanly to 0.5..5.0
        half_stars = np.clip(np.round(raw_scores * 2.0) / 2.0, 0.5, 5.0)

        for u_pos, (uid, r_val) in enumerate(zip(chosen_users, half_stars)):
            ratings_rows.append({
                "userId": int(uid),
                "movieId": mid,
                "rating": float(r_val),
                "timestamp": int(base_ts + idx * 5000 + u_pos * 137),
            })

        for t_idx, tag_text in enumerate(entry["tags"]):
            tags_rows.append({
                "userId": int(chosen_users[t_idx % len(chosen_users)]),
                "movieId": mid,
                "tag": tag_text,
                "timestamp": int(base_ts + idx * 5000 + t_idx * 91),
            })

    pd.DataFrame(movies_rows).to_csv(BOLLYWOOD_DIR / "bollywood_movies.csv", index=False)
    pd.DataFrame(links_rows).to_csv(BOLLYWOOD_DIR / "bollywood_links.csv", index=False)
    pd.DataFrame(ratings_rows).to_csv(BOLLYWOOD_DIR / "bollywood_ratings.csv", index=False)
    pd.DataFrame(tags_rows).to_csv(BOLLYWOOD_DIR / "bollywood_tags.csv", index=False)
    print(
        f"Wrote Bollywood extension: {len(movies_rows)} new movies (25 Bollywood total), "
        f"{len(ratings_rows)} ratings, {len(tags_rows)} tags -> {BOLLYWOOD_DIR}"
    )


if __name__ == "__main__":
    build_bollywood_extension()
