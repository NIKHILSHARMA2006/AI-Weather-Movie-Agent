from flask import Flask, render_template, request

from agent import run_agent

app = Flask(__name__)


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/search")
def search():
    query = request.form.get("query", "").strip()
    result = run_agent(query)

    if result["type"] == "weather":
        return render_template("weather_output.html", result=result)
    if result["type"] == "movie":
        return render_template("movie_output.html", result=result)
    if result["type"] == "story":
        return render_template("story_output.html", result=result)
    if result["type"] == "combined":
        return render_template("combined_output.html", result=result)

    return render_template("error.html", result=result)


if __name__ == "__main__":
    app.run(debug=True)
