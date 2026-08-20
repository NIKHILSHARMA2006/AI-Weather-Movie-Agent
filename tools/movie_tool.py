import json

import requests
from langchain.tools import tool

from config import REQUEST_TIMEOUT, TMDB_API_KEY, TMDB_BASE_URL


def _headers() -> dict:
    if not TMDB_API_KEY:
        raise ValueError("TMDB_API_KEY is missing from the .env file.")
    return {"accept": "application/json"}


@tool
def get_movie(movie_title: str) -> str:
    """Fetch movie information from TMDB for one movie title.
    Call this tool once for each requested movie.
    """
    title = movie_title.strip()
    if not title:
        return json.dumps({"kind": "movie", "error": "Movie title is empty."})

    try:
        search_response = requests.get(
            f"{TMDB_BASE_URL}/search/movie",
            headers=_headers(),
            params={
                "query": title,
                "include_adult": "false",
                "language": "en-US",
                "page": 1,
                "api_key": TMDB_API_KEY,
            },
            timeout=REQUEST_TIMEOUT,
        )
        search_response.raise_for_status()
        results = search_response.json().get("results", [])
        if not results:
            return json.dumps({
                "kind": "movie",
                "error": f"No TMDB movie found for '{title}'.",
                "requested_title": title,
            })

        movie = results[0]
        movie_id = movie["id"]

        details_response = requests.get(
            f"{TMDB_BASE_URL}/movie/{movie_id}",
            headers=_headers(),
            params={"language": "en-US", "api_key": TMDB_API_KEY},
            timeout=REQUEST_TIMEOUT,
        )
        details_response.raise_for_status()
        details = details_response.json()

        genres = [g.get("name") for g in details.get("genres", []) if g.get("name")]
        spoken_languages = [
            lang.get("english_name") or lang.get("name")
            for lang in details.get("spoken_languages", [])
            if lang.get("english_name") or lang.get("name")
        ]

        return json.dumps({
            "kind": "movie",
            "id": details.get("id"),
            "title": details.get("title") or movie.get("title"),
            "original_title": details.get("original_title"),
            "release_date": details.get("release_date"),
            "rating": details.get("vote_average"),
            "vote_count": details.get("vote_count"),
            "language": spoken_languages[0] if spoken_languages else details.get("original_language"),
            "genres": genres,
            "runtime": details.get("runtime"),
            "overview": details.get("overview") or "No synopsis is available from TMDB.",
            "poster_url": (
                f"https://image.tmdb.org/t/p/w500{details['poster_path']}"
                if details.get("poster_path") else None
            ),
            "backdrop_url": (
                f"https://image.tmdb.org/t/p/w1280{details['backdrop_path']}"
                if details.get("backdrop_path") else None
            ),
            "source": "TMDB",
        }, ensure_ascii=False)

    except requests.RequestException as exc:
        return json.dumps({
            "kind": "movie",
            "error": "Unable to reach TMDB right now.",
            "details": str(exc),
            "requested_title": title,
        }, ensure_ascii=False)
    except Exception as exc:
        return json.dumps({
            "kind": "movie",
            "error": str(exc),
            "requested_title": title,
        }, ensure_ascii=False)
