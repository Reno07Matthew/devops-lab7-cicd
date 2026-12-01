"""Student Grade API - a small Flask service used to demonstrate CI/CD with Jenkins and GitHub Actions."""
import os
import socket

from flask import Flask, jsonify, request

from app.grading import calculate_result, get_grade

app = Flask(__name__)
APP_VERSION = os.environ.get("APP_VERSION", "dev")


@app.get("/")
def index():
    return jsonify(
        app="Student Grade API",
        version=APP_VERSION,
        host=socket.gethostname(),
        endpoints=["/health", "/api/grade/<marks>", "POST /api/result"],
    )


@app.get("/health")
def health():
    return jsonify(status="UP", version=APP_VERSION)


@app.get("/api/grade/<marks>")
def grade(marks):
    try:
        return jsonify(marks=float(marks), grade=get_grade(marks))
    except ValueError as err:
        return jsonify(error=str(err)), 400


@app.post("/api/result")
def result():
    data = request.get_json(silent=True) or {}
    try:
        outcome = calculate_result(data.get("marks"))
    except ValueError as err:
        return jsonify(error=str(err)), 400
    outcome["name"] = data.get("name", "Unknown")
    return jsonify(outcome)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
