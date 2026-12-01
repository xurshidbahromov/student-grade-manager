from flask import Flask, redirect, render_template_string, request, url_for

app = Flask(__name__)
students = []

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
    <table>
        <thead>
            <tr><th>Name</th><th>Grade</th></tr>
        </thead>
        <tbody>
            {% for student in students %}
            <tr><td>{{ student["name"] }}</td><td>{{ student["grade"] }}</td></tr>
            {% else %}
            <tr><td colspan="2">No students added yet.</td></tr>
            {% endfor %}
        </tbody>
    </table>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def index():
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
                students.append({"name": name, "grade": grade})
                return redirect(url_for("index"))

    status_code = 400 if error else 200
    return render_template_string(
        HTML_TEMPLATE,
        students=students,
        error=error,
        name=name,
        grade=grade_text,
    ), status_code


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
