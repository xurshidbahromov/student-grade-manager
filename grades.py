def calculate_average(grades):
    valid_grades = [grade for grade in grades if is_valid_grade(grade)]
    if not valid_grades:
        return 0
    return sum(valid_grades) / len(valid_grades)

def get_highest_grade(grades):
    if not grades:
        return 0
    return max(grades)

def is_valid_grade(grade):
    return isinstance(grade, int) and 0 <= grade <= 100

def get_status(grade):
    if is_valid_grade(grade):
        return "Passed" if grade >= 60 else "Failed"
    return "Invalid Grade"
