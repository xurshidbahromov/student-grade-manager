import sys
import json
from flask import Flask, redirect, render_template_string, request, url_for

app = Flask(__name__)

@app.route('/')
def index():
    students = json.load('students.json')
    average_grade = calculate_average_grade(students)
    highest_grade_student = find_highest_grade_student(students)
    registered_students = count_registered_students(students)
    return render_template_string('''
        <html>
            <head>
                <title>Student Results</title>
            </head>
            <body>
                <h1>Student Results</h1>
                <p>Average Grade: {{ average_grade }}</p>
                <p>Highest Grade Student: {{ highest_grade_student }}</p>
                <p>Registered Students: {{ registered_students }}</p>
                <table>
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Name</th>
                            <th>Grade</th>
                            <th>Delete</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for student in students %}
                        <tr>
                            <td>{{ student['id'] }}</td>
                            <td>{{ student['name'] }}</td>
                            <td>{{ student['grade'] }}</td>
                            <td><a href="{{ url_for('delete_student', student_id=student['id']) }}">Delete</a></td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </body>
        </html>
    ''', average_grade=average_grade, highest_grade_student=highest_grade_student, registered_students=registered_students)

@app.route('/delete_student/<int:student_id>')
def delete_student(student_id):
    students = json.load('students.json')
    students = [student for student in students if student['id'] != student_id]
    json.dump(students, 'students.json', indent=4)
    return redirect(url_for('index'))

if __name__ == '__main__':
    greeting(sys.argv[1])
    app.run(debug=True)
