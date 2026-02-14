"""Skillindex - Documentation site for skills."""

from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/health")
def health() -> tuple[str, int]:
    """Health check endpoint."""
    return jsonify({"status": "ok"}), 200


@app.route("/skills")
def list_skills() -> tuple[str, int]:
    """List all skills."""
    # TODO: Implement skill listing from JSON file
    return jsonify({"skills": []}), 200


if __name__ == "__main__":
    app.run(debug=True)