import json
import os
from pathlib import Path

import grades
from flask import Flask, abort, redirect, render_template_string, request, url_for

app = Flask(__name__)
DATA_FILE = Path(os.environ.get("STUDENTS_FILE", str(Path(__file__).with_name("students.json"))))

HTML_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Student Grades</title>
</head>
<body>
    <h1>Student Grades</h1>
    {% if error %}
    <p role="alert">{{ error }}</p>
    {% endif %}
    <form method="post" action="{{ url_for('index') }}">
        <label for="name">Student name</label>
        <input id="name" name="name" type="text" value="{{ name }}" required>
        <label for="grade">Integer grade</label>
        <input id="grade" name="grade" type="number" step="1" value="{{ grade }}" required>
        <button type="submit">Add student</button>
    </form>
    <p>Average grade: {{ average_grade }}</p>
    <p>Highest-grade student:
        {% if highest_student %}
        {{ highest_student["name"] }} ({{ highest_student["grade"] }})
        {% else %}
        None
        {% endif %}
    </p>
    <p>Registered students: {{ registered_students }}</p>
    <table>
        <thead>
            <tr><th>ID</th><th>Name</th><th>Grade</th><th>Action</th></tr>
        </thead>
        <tbody>
            {% for student in students %}
            <tr>
                <td>{{ student["id"] }}</td>
                <td>{{ student["name"] }}</td>
                <td>{{ student["grade"] }}</td>
                <td>
                    <form method="post" action="{{ url_for('delete_student', student_id=student['id']) }}">
                        <button type="submit">Delete</button>
                    </form>
                </td>
            </tr>
            {% else %}
            <tr><td colspan="4">No students added yet.</td></tr>
            {% endfor %}
        </tbody>
    </table>
</body>
</html>
"""


def load_state():
    if not DATA_FILE.exists():
        return [], 1

    with DATA_FILE.open(encoding="utf-8") as file:
        stored_data = json.load(file)

    if isinstance(stored_data, list):
        stored_students = stored_data
        stored_next_id = 1
    elif isinstance(stored_data, dict):
        stored_students = stored_data.get("students", [])
        stored_next_id = int(stored_data.get("next_id", 1))
    else:
        raise ValueError("students.json must contain a list or an object.")

    highest_id = max((student["id"] for student in stored_students), default=0)
    return stored_students, max(stored_next_id, highest_id + 1)


def save_state(updated_students, updated_next_id):
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            {"students": updated_students, "next_id": updated_next_id},
            file,
            indent=2,
        )


def calculate_average_grade(records):
    if not records:
        return 0
    return round(sum(student["grade"] for student in records) / len(records), 2)


def find_highest_grade_student(records):
    return max(records, key=lambda student: student["grade"], default=None)


def count_registered_students(records):
    return len(records)


def get_status(grade):
    return "Passed" if grade >= 60 else "Failed"


students, next_student_id = load_state()


def render_index(error="", name="", grade=""):
    return render_template_string(
        HTML_TEMPLATE,
        students=students,
        average_grade=calculate_average_grade(students),
        highest_student=find_highest_grade_student(students),
        registered_students=count_registered_students(students),
        error=error,
        name=name,
        grade=grade,
    )


@app.route("/", methods=["GET", "POST"])
def index():
    global next_student_id

    error = ""
    name = ""
    grade_text = ""

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        grade_text = request.form.get("grade", "").strip()

        if not name:
            error = "Student name is required."
        else:
            try:
                grade = int(grade_text)
            except ValueError:
                error = "Grade must be an integer."
            else:
                if not grades.is_valid_grade(grade):
                    error = "Grade must be between 0 and 100."
                else:
                    student = {"id": next_student_id, "name": name, "grade": grade}
                    updated_students = students + [student]
                    save_state(updated_students, next_student_id + 1)
                    students.append(student)
                    next_student_id += 1
                    return redirect(url_for("index"))

    status_code = 400 if error else 200
    return render_index(error, name, grade_text), status_code


@app.post("/students/<int:student_id>/delete")
def delete_student(student_id):
    updated_students = [
        student for student in students if student["id"] != student_id
    ]
    if len(updated_students) == len(students):
        abort(404)

    save_state(updated_students, next_student_id)
    students[:] = updated_students
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
