from agent import _is_unsupported


def test_unsupported_query():
    assert _is_unsupported("Write a Python program", []) is True


def test_weather_query_not_unsupported():
    assert _is_unsupported("What is the weather in Chennai?", []) is False


def test_movie_query_not_unsupported():
    assert _is_unsupported("Tell me about Interstellar", []) is False
