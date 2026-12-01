import sys
import json

def calculate_average_grade(students):
    if not students:
        return 0
    total_grade = sum(student['grade'] for student in students)
    return total_grade / len(students)

def find_highest_grade_student(students):
    if not students:
        return None
    highest_grade = max(student['grade'] for student in students)
    return next(student for student in students if student['grade'] == highest_grade)

def count_registered_students(students):
    return len(students)

def greeting(name):
    print(f"Hey {name}")

if __name__ == '__main__':
    greeting(sys.argv[1])

# Load students from a JSON file
with open('students.json', 'r') as file:
    students = json.load(file)

# Calculate average grade
average_grade = calculate_average_grade(students)
print(f"Average Grade: {average_grade}")

# Find highest grade student
highest_grade_student = find_highest_grade_student(students)
print(f"Highest Grade Student: {highest_grade_student}")

# Count registered students
registered_students = count_registered_students(students)
print(f"Registered Students: {registered_students}")
