from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXTENSIONS_DIR = PROJECT_ROOT / "data" / "extensions"

# Curated catalog extension spanning Bollywood, New Hollywood (2019-2024), and South Indian cinema.
# - Existing MovieLens IDs (<200000) enrich sparse rating/tag coverage without duplicating movieId rows.
# - New IDs use dedicated ranges: 200001+ (Bollywood), 210001+ (Hollywood), 220001+ (South Indian).
CATALOG_EXTENSIONS = [
    # --- Bollywood (5 enriched MovieLens IDs + 20 new additions) ---
    {"movieId": 73881, "industry": "Bollywood", "title": "3 Idiots (2009)", "genres": "Comedy|Drama|Romance", "imdbId": "1187043", "tmdbId": 20453, "target_mean": 4.28, "n_ratings": 85, "tags": ["college", "friendship", "engineering", "inspiring", "Aamir Khan"]},
    {"movieId": 6776, "industry": "Bollywood", "title": "Lagaan: Once Upon a Time in India (2001)", "genres": "Comedy|Drama|Musical|Romance", "imdbId": "0169102", "tmdbId": 19666, "target_mean": 4.08, "n_ratings": 62, "tags": ["cricket", "historical", "period drama", "Aamir Khan", "music"]},
    {"movieId": 57183, "industry": "Bollywood", "title": "Like Stars on Earth (Taare Zameen Par) (2007)", "genres": "Drama", "imdbId": "0986264", "tmdbId": 7508, "target_mean": 4.18, "n_ratings": 58, "tags": ["emotional", "school", "dyslexia", "heartwarming", "inspiring"]},
    {"movieId": 120138, "industry": "Bollywood", "title": "PK (2014)", "genres": "Comedy|Drama|Fantasy|Mystery|Romance", "imdbId": "2338151", "tmdbId": 297222, "target_mean": 3.96, "n_ratings": 64, "tags": ["satire", "sci-fi comedy", "social commentary", "Rajkumar Hirani"]},
    {"movieId": 171751, "industry": "Bollywood", "title": "Munna Bhai M.B.B.S. (2003)", "genres": "Comedy|Drama", "imdbId": "0374887", "tmdbId": 21712, "target_mean": 4.04, "n_ratings": 54, "tags": ["comedy", "heartwarming", "medical", "feel-good"]},
    {"movieId": 200001, "industry": "Bollywood", "title": "Dangal (2016)", "genres": "Action|Drama", "imdbId": "5074352", "tmdbId": 360814, "target_mean": 4.24, "n_ratings": 78, "tags": ["wrestling", "sports drama", "biographical", "inspiring", "Aamir Khan"]},
    {"movieId": 200002, "industry": "Bollywood", "title": "Dilwale Dulhania Le Jayenge (1995)", "genres": "Comedy|Drama|Musical|Romance", "imdbId": "0112870", "tmdbId": 19404, "target_mean": 4.06, "n_ratings": 74, "tags": ["classic romance", "Shah Rukh Khan", "musical", "cult classic"]},
    {"movieId": 200003, "industry": "Bollywood", "title": "Sholay (1975)", "genres": "Action|Adventure|Comedy|Drama", "imdbId": "0073707", "tmdbId": 14138, "target_mean": 4.14, "n_ratings": 68, "tags": ["curry western", "classic", "friendship", "cult classic"]},
    {"movieId": 200004, "industry": "Bollywood", "title": "Zindagi Na Milegi Dobara (2011)", "genres": "Adventure|Comedy|Drama|Romance", "imdbId": "1562872", "tmdbId": 63574, "target_mean": 4.09, "n_ratings": 72, "tags": ["road trip", "friendship", "Spain", "feel-good", "coming-of-age"]},
    {"movieId": 200005, "industry": "Bollywood", "title": "Andhadhun (2018)", "genres": "Crime|Mystery|Thriller", "imdbId": "8108198", "tmdbId": 534780, "target_mean": 4.22, "n_ratings": 66, "tags": ["dark comedy", "twist ending", "thriller", "piano", "suspense"]},
    {"movieId": 200006, "industry": "Bollywood", "title": "Gangs of Wasseypur (2012)", "genres": "Action|Comedy|Crime|Drama|Thriller", "imdbId": "1954470", "tmdbId": 117691, "target_mean": 4.16, "n_ratings": 60, "tags": ["crime saga", "Anurag Kashyap", "gritty", "revenge", "dark humor"]},
    {"movieId": 200007, "industry": "Bollywood", "title": "Swades (2004)", "genres": "Drama", "imdbId": "0367110", "tmdbId": 14164, "target_mean": 4.15, "n_ratings": 52, "tags": ["NASA", "homeland", "inspiring", "Shah Rukh Khan", "social drama"]},
    {"movieId": 200008, "industry": "Bollywood", "title": "Rang De Basanti (2006)", "genres": "Comedy|Crime|Drama", "imdbId": "0405508", "tmdbId": 14174, "target_mean": 4.11, "n_ratings": 56, "tags": ["youth", "patriotism", "A.R. Rahman", "college", "rebellion"]},
    {"movieId": 200009, "industry": "Bollywood", "title": "Queen (2014)", "genres": "Adventure|Comedy|Drama", "imdbId": "3322420", "tmdbId": 247228, "target_mean": 3.98, "n_ratings": 48, "tags": ["solo travel", "empowerment", "Paris", "feel-good"]},
    {"movieId": 200010, "industry": "Bollywood", "title": "Barfi! (2012)", "genres": "Comedy|Drama|Romance", "imdbId": "2082197", "tmdbId": 127501, "target_mean": 3.95, "n_ratings": 46, "tags": ["visual storytelling", "whimsical", "romance", "Ranbir Kapoor"]},
    {"movieId": 200011, "industry": "Bollywood", "title": "Chak De! India (2007)", "genres": "Drama", "imdbId": "0871510", "tmdbId": 14166, "target_mean": 4.02, "n_ratings": 50, "tags": ["hockey", "sports", "teamwork", "inspiring", "Shah Rukh Khan"]},
    {"movieId": 200012, "industry": "Bollywood", "title": "Kahaani (2012)", "genres": "Mystery|Thriller", "imdbId": "1821480", "tmdbId": 93828, "target_mean": 4.05, "n_ratings": 52, "tags": ["Kolkata", "mystery", "twist ending", "female lead", "suspense"]},
    {"movieId": 200013, "industry": "Bollywood", "title": "Drishyam (2015)", "genres": "Crime|Drama|Mystery|Thriller", "imdbId": "4430212", "tmdbId": 348668, "target_mean": 4.07, "n_ratings": 55, "tags": ["alibi", "clever plot", "family thriller", "suspense"]},
    {"movieId": 200014, "industry": "Bollywood", "title": "Dil Chahta Hai (2001)", "genres": "Comedy|Drama|Romance", "imdbId": "0292490", "tmdbId": 4251, "target_mean": 4.01, "n_ratings": 51, "tags": ["friendship", "Goa", "coming-of-age", "modern classic"]},
    {"movieId": 200015, "industry": "Bollywood", "title": "Rockstar (2011)", "genres": "Drama|Musical|Romance", "imdbId": "1839596", "tmdbId": 78226, "target_mean": 3.82, "n_ratings": 44, "tags": ["A.R. Rahman", "music", "passion", "heartbreak"]},
    {"movieId": 200016, "industry": "Bollywood", "title": "Bajrangi Bhaijaan (2015)", "genres": "Adventure|Comedy|Drama", "imdbId": "3863552", "tmdbId": 348892, "target_mean": 3.91, "n_ratings": 47, "tags": ["emotional", "cross-border", "heartwarming", "family"]},
    {"movieId": 200017, "industry": "Bollywood", "title": "My Name Is Khan (2010)", "genres": "Drama|Romance", "imdbId": "1188996", "tmdbId": 26022, "target_mean": 3.84, "n_ratings": 45, "tags": ["drama", "social message", "emotional", "Shah Rukh Khan"]},
    {"movieId": 200018, "industry": "Bollywood", "title": "Tumbbad (2018)", "genres": "Drama|Fantasy|Horror|Thriller", "imdbId": "8239946", "tmdbId": 538858, "target_mean": 4.17, "n_ratings": 49, "tags": ["folk horror", "cinematography", "atmospheric", "greed", "mythology"]},
    {"movieId": 200019, "industry": "Bollywood", "title": "Devdas (2002)", "genres": "Drama|Musical|Romance", "imdbId": "0238936", "tmdbId": 14231, "target_mean": 3.68, "n_ratings": 42, "tags": ["tragedy", "grand sets", "musical", "classic novel"]},
    {"movieId": 200020, "industry": "Bollywood", "title": "Jab We Met (2007)", "genres": "Comedy|Drama|Romance", "imdbId": "1093370", "tmdbId": 14193, "target_mean": 3.88, "n_ratings": 46, "tags": ["rom-com", "train journey", "feel-good", "dialogue"]},

    # --- New Hollywood (2019-2024 additions) ---
    {"movieId": 210001, "industry": "Hollywood", "title": "Oppenheimer (2023)", "genres": "Drama|Thriller|IMAX", "imdbId": "15398776", "tmdbId": 872585, "target_mean": 4.26, "n_ratings": 88, "tags": ["Christopher Nolan", "biographical", "atomic bomb", "IMAX", "Oscar winner"]},
    {"movieId": 210002, "industry": "Hollywood", "title": "Dune: Part Two (2024)", "genres": "Action|Adventure|Sci-Fi|IMAX", "imdbId": "15239678", "tmdbId": 693134, "target_mean": 4.24, "n_ratings": 82, "tags": ["Denis Villeneuve", "sci-fi epic", "desert", "Hans Zimmer", "IMAX"]},
    {"movieId": 210003, "industry": "Hollywood", "title": "Spider-Man: Across the Spider-Verse (2023)", "genres": "Action|Adventure|Animation|Sci-Fi", "imdbId": "9362722", "tmdbId": 569094, "target_mean": 4.21, "n_ratings": 76, "tags": ["multiverse", "animation", "stylish", "soundtrack"]},
    {"movieId": 210004, "industry": "Hollywood", "title": "Everything Everywhere All at Once (2022)", "genres": "Action|Adventure|Comedy|Sci-Fi", "imdbId": "6710474", "tmdbId": 545611, "target_mean": 4.02, "n_ratings": 74, "tags": ["multiverse", "absurd", "family", "Oscar winner"]},
    {"movieId": 210005, "industry": "Hollywood", "title": "Top Gun: Maverick (2022)", "genres": "Action|Drama|IMAX", "imdbId": "1745960", "tmdbId": 361743, "target_mean": 4.12, "n_ratings": 78, "tags": ["aviation", "fighter jets", "Tom Cruise", "sequel"]},
    {"movieId": 210006, "industry": "Hollywood", "title": "Joker (2019)", "genres": "Crime|Drama|Thriller", "imdbId": "7286456", "tmdbId": 475557, "target_mean": 4.06, "n_ratings": 80, "tags": ["Joaquin Phoenix", "character study", "Gotham", "psychological"]},
    {"movieId": 210007, "industry": "Hollywood", "title": "Dune (2021)", "genres": "Adventure|Drama|Sci-Fi|IMAX", "imdbId": "1160419", "tmdbId": 438631, "target_mean": 3.98, "n_ratings": 72, "tags": ["Denis Villeneuve", "Arrakis", "worldbuilding", "sci-fi"]},
    {"movieId": 210008, "industry": "Hollywood", "title": "The Batman (2022)", "genres": "Action|Crime|Drama|Mystery", "imdbId": "1877830", "tmdbId": 414906, "target_mean": 3.94, "n_ratings": 70, "tags": ["noir", "detective", "Gotham", "Robert Pattinson"]},
    {"movieId": 210009, "industry": "Hollywood", "title": "Avengers: Endgame (2019)", "genres": "Action|Adventure|Sci-Fi|IMAX", "imdbId": "4154796", "tmdbId": 299534, "target_mean": 4.08, "n_ratings": 84, "tags": ["MCU", "time travel", "finale", "ensemble"]},
    {"movieId": 210010, "industry": "Hollywood", "title": "Knives Out (2019)", "genres": "Comedy|Crime|Drama|Mystery|Thriller", "imdbId": "8946378", "tmdbId": 546554, "target_mean": 3.97, "n_ratings": 68, "tags": ["whodunit", "Daniel Craig", "Rian Johnson", "clever plot"]},
    {"movieId": 210011, "industry": "Hollywood", "title": "1917 (2019)", "genres": "Action|Drama|War|IMAX", "imdbId": "8579674", "tmdbId": 530915, "target_mean": 4.09, "n_ratings": 66, "tags": ["one-shot", "World War I", "cinematography", "Sam Mendes"]},
    {"movieId": 210012, "industry": "Hollywood", "title": "Ford v Ferrari (2019)", "genres": "Action|Drama", "imdbId": "1950186", "tmdbId": 359724, "target_mean": 4.05, "n_ratings": 64, "tags": ["racing", "Le Mans", "Christian Bale", "Matt Damon"]},
    {"movieId": 210013, "industry": "Hollywood", "title": "Spider-Man: No Way Home (2021)", "genres": "Action|Adventure|Fantasy|Sci-Fi", "imdbId": "10872600", "tmdbId": 634649, "target_mean": 3.99, "n_ratings": 74, "tags": ["multiverse", "nostalgia", "MCU", "superhero"]},
    {"movieId": 210014, "industry": "Hollywood", "title": "Tenet (2020)", "genres": "Action|Sci-Fi|Thriller|IMAX", "imdbId": "6723592", "tmdbId": 577922, "target_mean": 3.68, "n_ratings": 62, "tags": ["time inversion", "Christopher Nolan", "espionage", "puzzle"]},
    {"movieId": 210015, "industry": "Hollywood", "title": "John Wick: Chapter 4 (2023)", "genres": "Action|Crime|Thriller", "imdbId": "10366206", "tmdbId": 603692, "target_mean": 3.93, "n_ratings": 60, "tags": ["choreography", "Keanu Reeves", "neon", "action"]},
    {"movieId": 210016, "industry": "Hollywood", "title": "Poor Things (2023)", "genres": "Comedy|Drama|Romance|Sci-Fi", "imdbId": "14230458", "tmdbId": 792307, "target_mean": 3.89, "n_ratings": 54, "tags": ["Emma Stone", "surreal", "Yorgos Lanthimos", "dark comedy"]},
    {"movieId": 210017, "industry": "Hollywood", "title": "The Holdovers (2023)", "genres": "Comedy|Drama", "imdbId": "14849194", "tmdbId": 840430, "target_mean": 3.96, "n_ratings": 52, "tags": ["boarding school", "1970s", "heartwarming", "Paul Giamatti"]},
    {"movieId": 210018, "industry": "Hollywood", "title": "Killers of the Flower Moon (2023)", "genres": "Crime|Drama|Mystery", "imdbId": "5537002", "tmdbId": 466420, "target_mean": 3.85, "n_ratings": 56, "tags": ["Martin Scorsese", "historical crime", "Leonardo DiCaprio"]},
    {"movieId": 210019, "industry": "Hollywood", "title": "Barbie (2023)", "genres": "Adventure|Comedy|Fantasy", "imdbId": "1517268", "tmdbId": 346698, "target_mean": 3.58, "n_ratings": 64, "tags": ["Greta Gerwig", "satire", "Margot Robbie", "pop culture"]},
    {"movieId": 210020, "industry": "Hollywood", "title": "Past Lives (2023)", "genres": "Drama|Romance", "imdbId": "13238346", "tmdbId": 666277, "target_mean": 3.97, "n_ratings": 50, "tags": ["bittersweet", "longing", "A24", "Celine Song"]},

    # --- South Indian Cinema (Telugu, Tamil, Malayalam, Kannada) ---
    {"movieId": 220001, "industry": "South Indian", "title": "RRR (2022)", "genres": "Action|Adventure|Drama|IMAX", "imdbId": "8178634", "tmdbId": 579974, "target_mean": 4.18, "n_ratings": 82, "tags": ["Telugu", "S.S. Rajamouli", "period action", "brotherhood", "Oscar winner"]},
    {"movieId": 220002, "industry": "South Indian", "title": "Baahubali: The Beginning (2015)", "genres": "Action|Adventure|Drama|Fantasy", "imdbId": "2631186", "tmdbId": 256040, "target_mean": 4.02, "n_ratings": 72, "tags": ["Telugu", "mythological epic", "S.S. Rajamouli", "visual effects"]},
    {"movieId": 220003, "industry": "South Indian", "title": "Baahubali 2: The Conclusion (2017)", "genres": "Action|Adventure|Drama|Fantasy|IMAX", "imdbId": "4849438", "tmdbId": 350312, "target_mean": 4.14, "n_ratings": 76, "tags": ["Telugu", "epic finale", "S.S. Rajamouli", "royal intrigue"]},
    {"movieId": 220004, "industry": "South Indian", "title": "K.G.F: Chapter 1 (2018)", "genres": "Action|Crime|Drama", "imdbId": "7838252", "tmdbId": 564147, "target_mean": 4.04, "n_ratings": 68, "tags": ["Kannada", "Prashanth Neel", "gold fields", "Yash", "mass action"]},
    {"movieId": 220005, "industry": "South Indian", "title": "K.G.F: Chapter 2 (2022)", "genres": "Action|Crime|Drama|IMAX", "imdbId": "10698680", "tmdbId": 587412, "target_mean": 4.06, "n_ratings": 70, "tags": ["Kannada", "gangster epic", "Yash", "elevation"]},
    {"movieId": 220006, "industry": "South Indian", "title": "Kantara (2022)", "genres": "Action|Adventure|Drama|Mystery|Thriller", "imdbId": "15327088", "tmdbId": 899112, "target_mean": 4.15, "n_ratings": 66, "tags": ["Kannada", "folklore", "Rishab Shetty", "climax", "forest myth"]},
    {"movieId": 220007, "industry": "South Indian", "title": "Vikram (2022)", "genres": "Action|Crime|Thriller", "imdbId": "9179430", "tmdbId": 661791, "target_mean": 4.13, "n_ratings": 72, "tags": ["Tamil", "Lokesh Kanagaraj", "Kamal Haasan", "action thriller"]},
    {"movieId": 220008, "industry": "South Indian", "title": "Kaithi (2019)", "genres": "Action|Crime|Thriller", "imdbId": "9900782", "tmdbId": 593402, "target_mean": 4.11, "n_ratings": 58, "tags": ["Tamil", "single night", "no songs", "truck chase", "Lokesh Kanagaraj"]},
    {"movieId": 220009, "industry": "South Indian", "title": "Jai Bhim (2021)", "genres": "Crime|Drama|Mystery", "imdbId": "15097216", "tmdbId": 836776, "target_mean": 4.24, "n_ratings": 64, "tags": ["Tamil", "courtroom drama", "Suriya", "human rights", "true story"]},
    {"movieId": 220010, "industry": "South Indian", "title": "96 (2018)", "genres": "Drama|Romance", "imdbId": "7019842", "tmdbId": 495586, "target_mean": 4.12, "n_ratings": 54, "tags": ["Tamil", "reunion", "nostalgic romance", "Vijay Sethupathi"]},
    {"movieId": 220011, "industry": "South Indian", "title": "Super Deluxe (2019)", "genres": "Comedy|Crime|Drama|Thriller", "imdbId": "7019942", "tmdbId": 477462, "target_mean": 4.05, "n_ratings": 50, "tags": ["Tamil", "hyperlink", "dark humor", "nonlinear"]},
    {"movieId": 220012, "industry": "South Indian", "title": "Soorarai Pottru (2020)", "genres": "Action|Drama", "imdbId": "10189514", "tmdbId": 593152, "target_mean": 4.17, "n_ratings": 56, "tags": ["Tamil", "aviation", "underdog", "Suriya", "inspiring"]},
    {"movieId": 220013, "industry": "South Indian", "title": "Drishyam (2013)", "genres": "Crime|Drama|Mystery|Thriller", "imdbId": "3417422", "tmdbId": 244772, "target_mean": 4.20, "n_ratings": 60, "tags": ["Malayalam", "Mohanlal", "crime cover-up", "twist ending", "original"]},
    {"movieId": 220014, "industry": "South Indian", "title": "Kumbalangi Nights (2019)", "genres": "Comedy|Drama|Romance", "imdbId": "8413338", "tmdbId": 574982, "target_mean": 4.16, "n_ratings": 54, "tags": ["Malayalam", "brothers", "Kochi", "slice of life", "Fahadh Faasil"]},
    {"movieId": 220015, "industry": "South Indian", "title": "Premam (2015)", "genres": "Comedy|Drama|Romance", "imdbId": "4679210", "tmdbId": 341895, "target_mean": 4.03, "n_ratings": 52, "tags": ["Malayalam", "coming-of-age", "three stages of love", "Nivin Pauly"]},
    {"movieId": 220016, "industry": "South Indian", "title": "Aavesham (2024)", "genres": "Action|Comedy|Crime", "imdbId": "26660021", "tmdbId": 1088514, "target_mean": 4.01, "n_ratings": 56, "tags": ["Malayalam", "Fahadh Faasil", "college", "gangster comedy"]},
    {"movieId": 220017, "industry": "South Indian", "title": "Manjummel Boys (2024)", "genres": "Adventure|Drama|Thriller", "imdbId": "26458038", "tmdbId": 1070368, "target_mean": 4.11, "n_ratings": 54, "tags": ["Malayalam", "survival", "Guna caves", "friendship", "true story"]},
    {"movieId": 220018, "industry": "South Indian", "title": "Rangasthalam (2018)", "genres": "Action|Drama", "imdbId": "7392212", "tmdbId": 506253, "target_mean": 4.00, "n_ratings": 50, "tags": ["Telugu", "village politics", "Sukumar", "Ram Charan", "period drama"]},
    {"movieId": 220019, "industry": "South Indian", "title": "Mahanati (2018)", "genres": "Drama", "imdbId": "7465992", "tmdbId": 497049, "target_mean": 4.09, "n_ratings": 48, "tags": ["Telugu", "biographical", "Savitri", "classic cinema", "Keerthy Suresh"]},
    {"movieId": 220020, "industry": "South Indian", "title": "Eega (2012)", "genres": "Action|Comedy|Fantasy", "imdbId": "2258337", "tmdbId": 101907, "target_mean": 3.88, "n_ratings": 46, "tags": ["Telugu", "reincarnation", "housefly", "S.S. Rajamouli", "inventive"]},
]


def build_catalog_extensions() -> None:
    """Write curated Bollywood, New Hollywood, and South Indian supplement CSVs into data/extensions/."""
    EXTENSIONS_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)

    movies_rows = []
    links_rows = []
    ratings_rows = []
    tags_rows = []
    base_ts = 1525000000

    for idx, entry in enumerate(CATALOG_EXTENSIONS):
        mid = int(entry["movieId"])
        if mid >= 200000:
            movies_rows.append({
                "movieId": mid,
                "title": entry["title"],
                "genres": entry["genres"],
                "industry": entry["industry"],
            })
            links_rows.append({
                "movieId": mid,
                "imdbId": entry["imdbId"],
                "tmdbId": entry["tmdbId"],
            })

        n_r = int(entry["n_ratings"])
        genres = entry["genres"]
        if "Sci-Fi" in genres or "IMAX" in genres:
            pool = np.arange(1, 360)
        elif "Crime" in genres or "Thriller" in genres or "Horror" in genres:
            pool = np.arange(40, 380)
        elif "Musical" in genres or "Romance" in genres:
            pool = np.arange(200, 580)
        else:
            pool = np.arange(100, 611)

        chosen_users = rng.choice(pool, size=n_r, replace=False)
        raw_scores = rng.normal(loc=float(entry["target_mean"]), scale=0.72, size=n_r)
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

    pd.DataFrame(movies_rows).to_csv(EXTENSIONS_DIR / "movies.csv", index=False)
    pd.DataFrame(links_rows).to_csv(EXTENSIONS_DIR / "links.csv", index=False)
    pd.DataFrame(ratings_rows).to_csv(EXTENSIONS_DIR / "ratings.csv", index=False)
    pd.DataFrame(tags_rows).to_csv(EXTENSIONS_DIR / "tags.csv", index=False)
    print(
        f"Wrote catalog extensions: {len(movies_rows)} new movies "
        f"(Bollywood + New Hollywood + South Indian), {len(ratings_rows)} ratings, "
        f"{len(tags_rows)} tags -> {EXTENSIONS_DIR}"
    )


if __name__ == "__main__":
    build_catalog_extensions()
