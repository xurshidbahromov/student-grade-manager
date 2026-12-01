from flask import Flask, render_template_string, request

app = Flask(__name__)

# List to store student records
students = []

@app.route('/')
def index():
    return render_template_string('''
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Student Records</title>
        </head>
        <body>
            <h1>Student Records</h1>
            <form method="post">
                <label for="name">Name:</label>
                <input type="text" id="name" name="name" required>
                <br>
                <label for="grade">Grade:</label>
                <input type="number" id="grade" name="grade" required>
                <br>
                <button type="submit">Add Student</button>
            </form>
            <table border="1">
                <tr>
                    <th>Name</th>
                    <th>Grade</th>
                </tr>
                {% for student in students %}
                <tr>
                    <td>{{ student['name'] }}</td>
                    <td>{{ student['grade'] }}</td>
                </tr>
                {% endfor %}
            </table>
        </body>
        </html>
    ''')

@app.route('/add_student', methods=['POST'])
def add_student():
    name = request.form['name']
    grade = request.form['grade']
    
    if not name:
        return render_template_string('''
            <!DOCTYPE html>
            <html lang="en">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>Error</title>
            </head>
            <body>
                <h1>Error</h1>
                <p>Name cannot be empty.</p>
            </body>
            </html>
        ''')
    
    if not isinstance(grade, int):
        return render_template_string('''
            <!DOCTYPE html>
            <html lang="en">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>Error</title>
            </head>
            <body>
                <h1>Error</h1>
                <p>Grade must be an integer.</p>
            </body>
            </html>
        ''')
    
    students.append({'name': name, 'grade': grade})
    
    return render_template_string('''
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Success</title>
        </head>
        <body>
            <h1>Success</h1>
            <p>Student added successfully.</p>
        </body>
        </html>
    ''')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
