# Weather & Movie AI Agent

A Flask + LangChain v1 + Ollama/Llama application that is intentionally limited to weather and movie queries.

## Features

- Weather via Open-Meteo, with no Open-Meteo API key.
- Movie search/details via TMDB API.
- Ollama + Llama through LangChain.
- Multiple weather locations in one query.
- Multiple movies in one query.
- Weather + movie in one query.
- Past weather dates using Open-Meteo historical data.
- Current weather.
- Future weather within Open-Meteo's currently available forecast horizon.
- Movie story/synopsis-only output.
- Unsupported-query warning page.
- Professional responsive UI.
- Basic automated tests.

## Project structure

```text
AI_AGENT/
├── app.py
├── agent.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── tools/
│   ├── __init__.py
│   ├── weather_tool.py
│   └── movie_tool.py
├── templates/
│   ├── index.html
│   ├── weather_output.html
│   ├── movie_output.html
│   ├── combined_output.html
│   ├── story_output.html
│   └── error.html
├── static/
│   ├── css/style.css
│   └── js/script.js
└── tests/
    ├── test_date_parser.py
    ├── test_weather.py
    └── test_movie.py
```

## Setup

1. Install Python 3.11 or newer.
2. Install Ollama and make sure it is running.
3. Pull the configured Llama model:

```bash
ollama pull llama3.2:3b
```

4. Create and activate a virtual environment.
5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Copy `.env.example` to `.env`.
7. Put your TMDB API key in `.env`.
8. Start Flask:

```bash
python app.py
```

9. Open `http://127.0.0.1:5000`.

## Example queries

```text
What's the weather in Chennai?
Compare the weather in Chennai and Bangalore.
What was the weather in Chennai on 5 August 2025?
What's the weather in Bangalore tomorrow?
What's the weather in Chennai on 15 August 2026?
Tell me about Chennai Express.
Tell me the story of Chennai Express.
What's the weather in Chennai and tell me about Chennai Express?
```

## Important Open-Meteo date behavior

Open-Meteo's live Forecast API supports up to 16 forecast days. Its historical weather API provides much older historical data, including data back to 1940 depending on the selected historical dataset. Therefore, the application does not pretend that an arbitrary far-future date is available. If Open-Meteo does not provide the requested future date, the tool returns a clear availability message instead of inventing data.

## Tests

Run:

```bash
pytest -q
```
