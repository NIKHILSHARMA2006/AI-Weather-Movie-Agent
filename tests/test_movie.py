import json
from unittest.mock import Mock, patch

from tools.movie_tool import get_movie


@patch("tools.movie_tool.requests.get")
def test_movie_tool(mock_get):
    search = Mock()
    search.raise_for_status.return_value = None
    search.json.return_value = {"results": [{"id": 123, "title": "Example Movie"}]}

    details = Mock()
    details.raise_for_status.return_value = None
    details.json.return_value = {
        "id": 123,
        "title": "Example Movie",
        "original_title": "Example Movie",
        "release_date": "2026-01-01",
        "vote_average": 8.1,
        "vote_count": 100,
        "original_language": "en",
        "spoken_languages": [{"english_name": "English"}],
        "genres": [{"name": "Drama"}],
        "runtime": 120,
        "overview": "A test synopsis.",
        "poster_path": None,
        "backdrop_path": None,
    }

    mock_get.side_effect = [search, details]

    result = json.loads(get_movie.invoke({"movie_title": "Example Movie"}))
    assert result["title"] == "Example Movie"
    assert result["overview"] == "A test synopsis."
