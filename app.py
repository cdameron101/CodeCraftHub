
from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import json
import os

app = Flask(__name__)
CORS(app, origins=["http://127.0.0.1:5500"])

# JSON file used to store course data
DATA_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "courses.json"
)


# Allowed course statuses
VALID_STATUSES = [
    "Not Started",
    "In Progress",
    "Completed"
]


# Create the JSON file if it does not exist
def initialize_file():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w") as file:
            json.dump([], file)


# Read courses from the JSON file
def load_courses():
    with open(DATA_FILE, "r") as file:
        return json.load(file)


# Save courses to the JSON file
def save_courses(courses):
    with open(DATA_FILE, "w") as file:
        json.dump(courses, file, indent=4)


# Validate course information
def validate_course(data):
    if not isinstance(data, dict):
        return "A valid JSON object is required."

    required_fields = [
        "name",
        "description",
        "target_date",
        "status"
    ]

    for field in required_fields:
        if (
            field not in data
            or not isinstance(data[field], str)
            or not data[field].strip()
        ):
            return f"Missing or invalid required field: {field}"

    if data["status"] not in VALID_STATUSES:
        return (
            "Invalid status. Use Not Started, "
            "In Progress, or Completed."
        )

    try:
        date = datetime.strptime(
            data["target_date"], "%Y-%m-%d"
        )
        if date.strftime("%Y-%m-%d") != data["target_date"]:
            raise ValueError
    except ValueError:
        return "Invalid target_date. Use YYYY-MM-DD format."

    return None


# Handle file read and write errors
@app.errorhandler(OSError)
@app.errorhandler(json.JSONDecodeError)
def handle_file_error(error):
    return jsonify({
        "error": "Unable to read or write course data."
    }), 500


# Home route
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Welcome to CodeCraftHub API"
    }), 200


# CREATE: Add a new course
@app.route("/api/courses", methods=["POST"])
def create_course():
    data = request.get_json(silent=True)

    error = validate_course(data)

    if error:
        return jsonify({"error": error}), 400

    courses = load_courses()

    new_id = max(
        (course["id"] for course in courses),
        default=0
    ) + 1

    new_course = {
        "id": new_id,
        "name": data["name"],
        "description": data["description"],
        "target_date": data["target_date"],
        "status": data["status"],
        "created_at": datetime.now().isoformat()
    }

    courses.append(new_course)
    save_courses(courses)

    return jsonify(new_course), 201


# READ: Get all courses
@app.route("/api/courses", methods=["GET"])
def get_courses():
    courses = load_courses()
    return jsonify(courses), 200


# READ: Get a specific course
@app.route("/api/courses/<int:course_id>", methods=["GET"])
def get_course(course_id):
    courses = load_courses()

    for course in courses:
        if course["id"] == course_id:
            return jsonify(course), 200

    return jsonify({
        "error": "Course not found."
    }), 404


# UPDATE: Update an existing course
@app.route("/api/courses/<int:course_id>", methods=["PUT"])
def update_course(course_id):
    courses = load_courses()
    data = request.get_json(silent=True)

    for course in courses:
        if course["id"] == course_id:

            error = validate_course(data)

            if error:
                return jsonify({"error": error}), 400

            course["name"] = data["name"]
            course["description"] = data["description"]
            course["target_date"] = data["target_date"]
            course["status"] = data["status"]

            save_courses(courses)

            return jsonify(course), 200

    return jsonify({
        "error": "Course not found."
    }), 404


# DELETE: Remove a course
@app.route("/api/courses/<int:course_id>", methods=["DELETE"])
def delete_course(course_id):
    courses = load_courses()

    for course in courses:
        if course["id"] == course_id:
            courses.remove(course)
            save_courses(courses)

            return jsonify({
                "message": "Course deleted successfully."
            }), 200

    return jsonify({
        "error": "Course not found."
    }), 404


# Initialize storage
initialize_file()


@app.route("/api/courses/stats", methods=["GET"])
def get_course_stats():
    courses = load_courses()

    status_counts = {
        "Not Started": 0,
        "In Progress": 0,
        "Completed": 0
    }

    for course in courses:
        status = course.get("status")
        if status in status_counts:
            status_counts[status] += 1

    return jsonify({
        "total_courses": len(courses),
        "status_counts": status_counts
    }), 200


# Start the Flask server
if __name__ == "__main__":
    app.run(debug=True, port=5000)
