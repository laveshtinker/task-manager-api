"""
Simple Backend API - Task Manager
-----------------------------------
A minimal REST API built with Flask that demonstrates:
  - GET and POST endpoints (plus PUT/DELETE for completeness)
  - Handling user input (JSON request bodies, path params)
  - Basic data validation with clear error responses

Data is stored in-memory (a Python list) for simplicity. Restarting
the server resets the data. Swap this out for a real database
(SQLite, PostgreSQL, MongoDB, etc.) when you're ready to persist data.
"""

from flask import Flask, jsonify, request
from datetime import datetime
import itertools

app = Flask(__name__)

# ---------------------------------------------------------------------------
# In-memory "database"
# ---------------------------------------------------------------------------
tasks = []
id_counter = itertools.count(1)  # auto-incrementing IDs: 1, 2, 3, ...


def seed_data():
    """Add a couple of sample tasks so the API isn't empty on first run."""
    for title, done in [("Learn Flask basics", False), ("Build first API", True)]:
        tasks.append({
            "id": next(id_counter),
            "title": title,
            "completed": done,
            "created_at": datetime.utcnow().isoformat() + "Z"
        })


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------
def find_task(task_id):
    """Return the task dict with the given id, or None if not found."""
    return next((t for t in tasks if t["id"] == task_id), None)


def validate_task_payload(data, partial=False):
    """
    Validate incoming task data.

    Returns (is_valid, error_message).
    If partial=True, fields are optional (used for updates), but any
    field that IS present must still be the correct type/value.
    """
    if not isinstance(data, dict):
        return False, "Request body must be a JSON object."

    if "title" in data or not partial:
        title = data.get("title")
        if title is None:
            return False, "'title' is required."
        if not isinstance(title, str):
            return False, "'title' must be a string."
        if not title.strip():
            return False, "'title' cannot be empty."
        if len(title) > 200:
            return False, "'title' must be 200 characters or fewer."

    if "completed" in data:
        if not isinstance(data["completed"], bool):
            return False, "'completed' must be true or false."

    return True, None


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.route("/", methods=["GET"])
def home():
    """Simple health-check / welcome route."""
    return jsonify({
        "message": "Task Manager API is running.",
        "endpoints": {
            "GET /tasks": "List all tasks",
            "GET /tasks/<id>": "Get a single task",
            "POST /tasks": "Create a new task",
            "PUT /tasks/<id>": "Update an existing task",
            "DELETE /tasks/<id>": "Delete a task"
        }
    })


@app.route("/tasks", methods=["GET"])
def get_tasks():
    """
    GET /tasks
    Optional query param: ?completed=true|false to filter results.
    """
    completed_param = request.args.get("completed")
    result = tasks

    if completed_param is not None:
        if completed_param.lower() not in ("true", "false"):
            return jsonify({"error": "'completed' query param must be true or false."}), 400
        want = completed_param.lower() == "true"
        result = [t for t in tasks if t["completed"] == want]

    return jsonify({"count": len(result), "tasks": result}), 200


@app.route("/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    """GET /tasks/<id> - Fetch a single task by ID."""
    task = find_task(task_id)
    if task is None:
        return jsonify({"error": f"Task with id {task_id} not found."}), 404
    return jsonify(task), 200


@app.route("/tasks", methods=["POST"])
def create_task():
    """
    POST /tasks
    Body: { "title": "string", "completed": bool (optional, default false) }
    """
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    is_valid, error = validate_task_payload(data)
    if not is_valid:
        return jsonify({"error": error}), 400

    task = {
        "id": next(id_counter),
        "title": data["title"].strip(),
        "completed": data.get("completed", False),
        "created_at": datetime.utcnow().isoformat() + "Z"
    }
    tasks.append(task)
    return jsonify(task), 201


@app.route("/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    """
    PUT /tasks/<id>
    Body: any subset of { "title": "string", "completed": bool }
    """
    task = find_task(task_id)
    if task is None:
        return jsonify({"error": f"Task with id {task_id} not found."}), 404

    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    is_valid, error = validate_task_payload(data, partial=True)
    if not is_valid:
        return jsonify({"error": error}), 400

    if "title" in data:
        task["title"] = data["title"].strip()
    if "completed" in data:
        task["completed"] = data["completed"]

    return jsonify(task), 200


@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    """DELETE /tasks/<id> - Remove a task."""
    task = find_task(task_id)
    if task is None:
        return jsonify({"error": f"Task with id {task_id} not found."}), 404

    tasks.remove(task)
    return jsonify({"message": f"Task {task_id} deleted."}), 200


# ---------------------------------------------------------------------------
# Error handlers (nice JSON errors instead of default HTML pages)
# ---------------------------------------------------------------------------
@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Resource not found."}), 404


@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({"error": "Method not allowed on this endpoint."}), 405


@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Internal server error."}), 500


# Seed sample data at import time so it's present whether the app is run
# directly (python app.py) or served via a production WSGI server (gunicorn).
seed_data()

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    # host="0.0.0.0" is required so the app is reachable on cloud platforms
    # like Render, Railway, etc. debug=False is safer for production.
    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug_mode)
