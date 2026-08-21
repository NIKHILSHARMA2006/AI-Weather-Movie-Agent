# Weather & Movie AI Agent

A Flask-based AI agent that handles two types of requests:

* Weather-related queries
* Movie-related queries

The application uses LangChain v1 and Ollama for understanding the user's request, Open-Meteo for weather data, and TMDB for movie information.

## What the project does

The agent is designed to understand natural-language queries and route them to the appropriate tool.

For example:

* `What's the weather in Chennai?`
* `Compare the weather in Chennai and Bangalore.`
* `What was the weather in Chennai on 5 August 2025?`
* `What's the weather in Bangalore tomorrow?`
* `Tell me about Chennai Express.`
* `Tell me the story of Chennai Express.`
* `What's the weather in Chennai and tell me about Chennai Express?`

The application does not try to answer unrelated questions. If a request is outside the supported weather and movie functionality, the user is shown an unsupported-query message.

## Main features

### Weather

* Current weather information
* Weather for a specific date
* Tomorrow's weather
* Past weather using Open-Meteo historical data
* Future weather when the requested date is within the available forecast range
* Weather for multiple locations
* Weather comparison between locations
* Clear message when requested forecast data is not available

### Movies

* Movie search using TMDB
* Movie details
* Movie synopsis/story output
* Multiple movie queries
* Movie-related requests combined with weather queries

### Combined queries

The agent can handle requests containing both supported categories.

Example:

`What's the weather in Chennai and tell me about Chennai Express?`

The application identifies both parts of the request and displays the corresponding results.

## Technologies used

| Technology   | Purpose                    |
| ------------ | -------------------------- |
| Python       | Application development    |
| Flask        | Web application/backend    |
| LangChain v1 | Agent and tool integration |
| Ollama       | Local LLM runtime          |
| Llama 3.2 3B | Language model             |
| Open-Meteo   | Weather data               |
| TMDB API     | Movie data                 |
| HTML/CSS     | Frontend                   |
| JavaScript   | Frontend interactions      |
| Pytest       | Automated testing          |

## Project structure

```text
AI_AGENT/
│
├── app.py
├── agent.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── tools/
│   ├── __init__.py
│   ├── weather_tool.py
│   └── movie_tool.py
│
├── templates/
│   ├── index.html
│   ├── weather_output.html
│   ├── movie_output.html
│   ├── combined_output.html
│   ├── story_output.html
│   └── error.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
│
└── tests/
    ├── test_date_parser.py
    ├── test_weather.py
    └── test_movie.py
```

## How the application works

The basic flow is:

```text
User
  │
  ▼
Flask Web Interface
  │
  ▼
LangChain Agent
  │
  ├── Weather Tool ──► Open-Meteo
  │
  └── Movie Tool ────► TMDB
  │
  ▼
Formatted Result
  │
  ▼
Web Interface
```

Ollama runs the Llama model locally. LangChain is used to connect the model with the application's weather and movie tools.

## Requirements

Before running the project, make sure you have:

* Python 3.11 or newer
* Ollama
* A TMDB API key

Open-Meteo does not require an API key for the weather requests used by this project.

## Installation

### 1. Clone the repository

```bash
git clone <your-github-repository-url>
cd AI_AGENT
```

### 2. Create a virtual environment

Windows:

```bash
python -m venv .venv
```

Activate it:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and start Ollama

Install Ollama on your system and make sure the Ollama service is running.

Then download the model used by the application:

```bash
ollama pull llama3.2:3b
```

You can check that the model is available with:

```bash
ollama list
```

### 5. Configure the TMDB API key

Create a `.env` file from the example file.

Windows:

```bash
copy .env.example .env
```

Linux/macOS:

```bash
cp .env.example .env
```

Add your TMDB API key to `.env`.

Example:

```env
TMDB_API_KEY=your_tmdb_api_key
```

Do not commit the `.env` file to GitHub.

The `.gitignore` file should contain:

```text
.env
.venv/
__pycache__/
.pytest_cache/
*.pyc
```

### 6. Start the application

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

## Example queries

### Weather

```text
What's the weather in Chennai?
```

```text
What's the weather in Bangalore tomorrow?
```

```text
What was the weather in Chennai on 5 August 2025?
```

### Weather comparison

```text
Compare the weather in Chennai and Bangalore.
```

### Movie

```text
Tell me about Chennai Express.
```

### Movie story

```text
Tell me the story of Chennai Express.
```

### Combined request

```text
What's the weather in Chennai and tell me about Chennai Express?
```

## Weather date handling

The application uses two Open-Meteo endpoints depending on the requested date.

For recent and upcoming dates, it uses the forecast service.

For historical dates, it uses Open-Meteo's historical weather data when the requested date is supported.

The application does not generate or guess weather information when Open-Meteo cannot provide data for the requested date. Instead, it returns an availability message.

This is particularly important for future dates because forecast availability is limited.

## Movie data

Movie information is retrieved from TMDB.

The application requires a TMDB API key for movie searches and details.

The TMDB API is used only for movie-related functionality. The language model is not used as the source of movie data when the movie tool can retrieve the information from TMDB.

## Testing

The project includes basic automated tests for date parsing, weather functionality, and movie functionality.

Run the tests with:

```bash
pytest -q
```

If everything is configured correctly, pytest will display the test results in the terminal.

## Environment variables

The project uses environment variables for values that should not be stored directly in the source code.

Example `.env`:

```env
TMDB_API_KEY=your_tmdb_api_key
```

Keep `.env` local and do not upload it to GitHub.

## Limitations

This project intentionally supports a limited set of tasks.

The agent is designed for:

1. Weather
2. Movies

It is not intended to be a general-purpose chatbot.

Other limitations include:

* Weather availability depends on Open-Meteo.
* Future weather is limited by the available forecast range.
* Historical weather depends on the historical data available from Open-Meteo.
* Movie results depend on TMDB's available data.
* Ollama must be installed and running locally.
* The configured Llama model must be downloaded before starting the application.

## Why Ollama is used

Ollama allows the language model to run locally instead of requiring a hosted LLM API for the agent's language-understanding component.

The current configuration uses:

```text
llama3.2:3b
```

The model can be changed later by updating the application's configuration and downloading the corresponding Ollama model.

## Future improvements

Possible improvements for future versions include:

* Better handling of ambiguous locations
* More detailed weather comparisons
* Additional weather parameters
* Improved movie search ranking
* More automated tests
* Better error handling for external API failures
* Deployment using Docker
* Deployment to a cloud platform

## Author

**Nikhil Sharma R**

This project was built as part of my learning and practical work with Python, Flask, LangChain, local LLMs, APIs, and AI agents.

## License

This project is intended for educational and portfolio purposes.
