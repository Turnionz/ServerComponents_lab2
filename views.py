from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from flask import Flask, jsonify, request

from storage import db

app = Flask(__name__)


def error_response(code: str, message: str, status: int):
    return jsonify({"error": code, "message": message}), status


def parse_positive_int(value) -> int | None:
    if isinstance(value, bool):
        return None
    try:
        parsed = int(value)
        return parsed if parsed > 0 else None
    except (TypeError, ValueError):
        return None


def parse_decimal_amount(value) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        dec = Decimal(str(value))
        if not dec.is_finite() or dec <= 0:
            return None
        return float(round(dec, 2))
    except InvalidOperation:
        return None


# --- Healthcheck API ---
@app.route("/healthz/live", methods=["GET"])
def liveness_check():
    return jsonify(
        {
            "status": "alive",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    ), 200


@app.route("/healthz/ready", methods=["GET"])
def readiness_check():
    return jsonify(
        {
            "status": "ready",
            "database": "in_memory",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    ), 200


# --- Users API ---
@app.route("/users", methods=["GET"])
def get_users():
    return jsonify(db.list_users()), 200


@app.route("/user/<int:user_id>", methods=["GET"])
def get_user(user_id: int):
    user = db.get_user(user_id)
    if user is None:
        return error_response("not_found", f"User {user_id} not found", 404)
    return jsonify(user), 200


@app.route("/user", methods=["POST"])
def create_user():
    data = request.get_json(silent=True) or {}
    name = data.get("name")
    if not isinstance(name, str) or not name.strip():
        return error_response(
            "invalid_request",
            "Field 'name' is required and must be a non-empty string",
            400,
        )
    user = db.create_user(name.strip())
    return jsonify(user), 201


@app.route("/user/<int:user_id>", methods=["DELETE"])
def delete_user(user_id: int):
    if not db.delete_user(user_id):
        return error_response("not_found", f"User {user_id} not found", 404)
    return "", 204


# --- Categories API ---
@app.route("/category", methods=["GET"])
def get_categories():
    return jsonify(db.list_categories()), 200


@app.route("/category", methods=["POST"])
def create_category():
    data = request.get_json(silent=True) or {}
    name = data.get("name")
    if not isinstance(name, str) or not name.strip():
        return error_response(
            "invalid_request",
            "Field 'name' is required and must be a non-empty string",
            400,
        )
    category = db.create_category(name.strip())
    return jsonify(category), 201


@app.route("/category/<int:category_id>", methods=["DELETE"])
def delete_category(category_id: int):
    if not db.delete_category(category_id):
        return error_response("not_found", f"Category {category_id} not found", 404)
    return "", 204


# --- Records API ---
@app.route("/record", methods=["POST"])
def create_record():
    data = request.get_json(silent=True) or {}
    user_id = parse_positive_int(data.get("user_id"))
    category_id = parse_positive_int(data.get("category_id"))
    amount = parse_decimal_amount(data.get("amount"))

    if user_id is None or category_id is None or amount is None:
        return error_response(
            "invalid_request",
            "Fields 'user_id', 'category_id' (positive int) and 'amount' (> 0) "
            "are required",
            400,
        )

    if db.get_user(user_id) is None:
        return error_response("not_found", f"User {user_id} not found", 404)
    if db.get_category(category_id) is None:
        return error_response("not_found", f"Category {category_id} not found", 404)

    created_at = data.get("created_at")
    if created_at is not None and not isinstance(created_at, str):
        return error_response(
            "invalid_request",
            "Field 'created_at' must be an ISO-8601 timestamp string",
            400,
        )

    record = db.create_record(
        user_id=user_id,
        category_id=category_id,
        amount=amount,
        created_at=created_at,
    )
    return jsonify(record), 201


@app.route("/record/<int:record_id>", methods=["GET"])
def get_record(record_id: int):
    record = db.get_record(record_id)
    if record is None:
        return error_response("not_found", f"Record {record_id} not found", 404)
    return jsonify(record), 200


@app.route("/record/<int:record_id>", methods=["DELETE"])
def delete_record(record_id: int):
    if not db.delete_record(record_id):
        return error_response("not_found", f"Record {record_id} not found", 404)
    return "", 204


@app.route("/record", methods=["GET"])
def get_records_filtered():
    raw_user_id = request.args.get("user_id")
    raw_category_id = request.args.get("category_id")

    if not raw_user_id and not raw_category_id:
        return error_response(
            "invalid_request",
            "At least one query parameter ('user_id' or 'category_id') "
            "is required for filtration",
            400,
        )

    user_id = None
    if raw_user_id:
        user_id = parse_positive_int(raw_user_id)
        if user_id is None:
            return error_response(
                "invalid_request",
                "Query parameter 'user_id' must be a positive integer",
                400,
            )

    category_id = None
    if raw_category_id:
        category_id = parse_positive_int(raw_category_id)
        if category_id is None:
            return error_response(
                "invalid_request",
                "Query parameter 'category_id' must be a positive integer",
                400,
            )

    records = db.filter_records(user_id=user_id, category_id=category_id)
    return jsonify(records), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
