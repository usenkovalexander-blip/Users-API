from flask import Flask, jsonify, request

import utils

app = Flask(__name__)
utils.init_db()


def _error(status: int, detail: str):
    return jsonify({"detail": detail}), status


@app.get("/")
def root():
    return jsonify({
        "name": "Users API",
        "version": "1.0.0",
        "endpoints": {
            "health": "GET /health",
            "create_user": "POST /users",
            "get_user": "GET /users/{name}",
            "set_password": "POST /users/{user_id}/password",
            "mark_active": "POST /users/{user_id}/active",
            "active_users": "GET /active-users",
        },
    })


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.post("/users")
def create_user():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _error(400, "invalid JSON body")

    name = str(payload.get("name", "")).strip()
    if not name or len(name) > 100:
        return _error(400, "name must be between 1 and 100 characters")

    tags = payload.get("tags", [])
    if tags is None:
        tags = []
    if not isinstance(tags, list) or not all(isinstance(tag, str) for tag in tags):
        return _error(400, "tags must be an array of strings")

    password = payload.get("password")
    if password is not None:
        if not isinstance(password, str) or not password:
            return _error(400, "password must not be empty")

    try:
        user_id = utils.add_user(name, tags)
    except Exception as exc:
        if "UNIQUE constraint failed" in str(exc):
            return _error(409, f"User '{name}' already exists")
        return _error(500, "Failed to create user")

    if password is not None:
        utils.store_password(user_id, password)

    return jsonify({"id": user_id}), 201


@app.get("/users/<name>")
def get_user(name: str):
    user = utils.get_user_by_name(name)
    if user is None:
        return _error(404, f"User '{name}' not found")
    return jsonify(user)


@app.post("/users/<int:user_id>/password")
def set_password(user_id: int):
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _error(400, "invalid JSON body")

    password = payload.get("password")
    if not isinstance(password, str) or not password:
        return _error(400, "password must not be empty")

    utils.store_password(user_id, password)
    return "", 204


@app.post("/users/<int:user_id>/active")
def mark_active(user_id: int):
    utils.set_active(user_id)
    return "", 204


@app.get("/active-users")
def list_active_users():
    return jsonify({"user_ids": utils.get_active_users()})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
