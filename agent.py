import json
import re
from typing import Any

from langchain.agents import create_agent
from langchain_ollama import ChatOllama

from config import OLLAMA_BASE_URL, OLLAMA_MODEL
from tools.weather_tool import get_weather
from tools.movie_tool import get_movie

SYSTEM_PROMPT = """
You are a specialized AI agent for WEATHER and MOVIES only.

Supported:
1. Weather questions.
2. Movie questions.
3. Queries containing multiple weather locations.
4. Queries containing multiple movies.
5. Queries containing weather AND movies.
6. Weather questions with a specified date, including past, today, and future dates.
7. Weather comparisons.
8. Movie story/plot/synopsis requests.

Rules:
- NEVER answer unsupported topics from your own knowledge.
- For every weather location requested, call get_weather separately.
- For every movie requested, call get_movie separately.
- If a weather date is given, pass the exact date phrase or ISO date to get_weather.
- If the user asks for a movie story/plot/synopsis, still call get_movie; the application will display only the overview.
- Never invent API data.
- If a requested weather date is outside Open-Meteo's available range, the tool will report that limitation.
- Do not call tools for unsupported-only queries.
- After tool calls, give a very short confirmation. The application uses the tool results as the authoritative data.
"""

llm = ChatOllama(
    model=OLLAMA_MODEL,
    temperature=0,
    base_url=OLLAMA_BASE_URL,
)

agent = create_agent(
    model=llm,
    tools=[get_weather, get_movie],
    system_prompt=SYSTEM_PROMPT,
    name="weather_movie_agent",
)


def _content_to_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    return json.dumps(content, ensure_ascii=False)


def _extract_tool_results(messages: list[Any]) -> list[dict]:
    results = []
    for message in messages:
        if getattr(message, "type", None) != "tool":
            continue
        raw = _content_to_text(getattr(message, "content", ""))
        try:
            data = json.loads(raw)
            if isinstance(data, dict):
                results.append(data)
        except json.JSONDecodeError:
            continue
    return results


def _is_unsupported(query: str, tool_results: list[dict]) -> bool:
    if tool_results:
        return False
    lowered = query.lower()
    weather_words = {
        "weather", "temperature", "forecast", "rain", "raining",
        "humidity", "wind", "climate", "hot", "cold", "sunny",
        "cloudy", "storm", "precipitation"
    }
    movie_words = {
        "movie", "film", "cinema", "actor", "actress", "cast",
        "director", "release", "rating", "story", "plot", "synopsis",
        "trailer", "genre"
    }
    return not (
        any(word in lowered for word in weather_words)
        or any(word in lowered for word in movie_words)
    )


def run_agent(query: str) -> dict:
    query = query.strip()
    if not query:
        return {"type": "error", "message": "Please enter a weather or movie query."}

    try:
        result = agent.invoke({
            "messages": [{"role": "user", "content": query}]
        })
    except Exception as exc:
        return {
            "type": "error",
            "message": (
                "The AI agent could not complete the request. "
                "Make sure Ollama is running and the configured Llama model is installed."
            ),
            "technical": str(exc),
        }

    tool_results = _extract_tool_results(result.get("messages", []))

    if _is_unsupported(query, tool_results):
        return {
            "type": "error",
            "message": (
                "I am an agent trained to fetch only weather and movie details. "
                "Please try again for weather and movie queries."
            ),
        }

    if not tool_results:
        return {
            "type": "error",
            "message": (
                "I could not identify a supported weather or movie request. "
                "Please try again with a weather location or movie title."
            ),
        }

    weather_results = [item for item in tool_results if item.get("kind") == "weather"]
    movie_results = [item for item in tool_results if item.get("kind") == "movie"]

    story_only = bool(
        re.search(r"\b(story|plot|synopsis|plot summary)\b", query, re.I)
    )

    if weather_results and movie_results:
        return {
            "type": "combined",
            "query": query,
            "weather": weather_results,
            "movies": movie_results,
            "story_only": story_only,
        }

    if weather_results:
        return {
            "type": "weather",
            "query": query,
            "weather": weather_results,
        }

    return {
        "type": "story" if story_only else "movie",
        "query": query,
        "movies": movie_results,
    }
