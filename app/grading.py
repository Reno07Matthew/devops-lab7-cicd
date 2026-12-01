"""Business logic for the Student Grade API (kept free of Flask so it is easy to unit test)."""

GRADE_SCALE = [
    (90, "O"),
    (80, "A+"),
    (70, "A"),
    (60, "B+"),
    (50, "B"),
    (40, "C"),
    (0, "F"),
]


def validate_marks(marks):
    """Return marks as a float, or raise ValueError if they are not between 0 and 100."""
    if isinstance(marks, bool):
        raise ValueError("marks must be a number")
    try:
        value = float(marks)
    except (TypeError, ValueError):
        raise ValueError("marks must be a number")
    if value < 0 or value > 100:
        raise ValueError("marks must be between 0 and 100")
    return value


def get_grade(marks):
    """Convert a mark out of 100 into a letter grade."""
    value = validate_marks(marks)
    for cutoff, grade in GRADE_SCALE:
        if value >= cutoff:
            return grade
    return "F"


def calculate_result(subject_marks):
    """Return total, percentage, grade and pass/fail status for a list of subject marks."""
    if not isinstance(subject_marks, list) or not subject_marks:
        raise ValueError("marks must be a non-empty list")
    values = [validate_marks(m) for m in subject_marks]
    total = sum(values)
    percentage = round(total / len(values), 2)
    passed = all(v >= 40 for v in values)
    return {
        "subjects": len(values),
        "total": total,
        "percentage": percentage,
        "grade": get_grade(percentage) if passed else "F",
        "status": "PASS" if passed else "FAIL",
    }
