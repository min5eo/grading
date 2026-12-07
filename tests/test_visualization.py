import pandas as pd

from grading.visualization import grade_distribution, total_histogram


def test_grade_distribution_includes_each_grade_count_and_percentage() -> None:
    students = pd.DataFrame({"grade": ["A", "A", "B", "F"]})

    result = grade_distribution(students).set_index("등급")

    assert result["학생 수"].to_dict() == {"A": 2, "B": 1, "C": 0, "F": 1}
    assert result["비율 (%)"].to_dict() == {"A": 50.0, "B": 25.0, "C": 0.0, "F": 25.0}
    assert result["표시"].to_dict() == {
        "A": "2명 (50.0%)",
        "B": "1명 (25.0%)",
        "C": "0명 (0.0%)",
        "F": "1명 (25.0%)",
    }


def test_total_histogram_counts_each_student_once_in_the_correct_bin() -> None:
    students = pd.DataFrame({"total": [0, 10, 60, 100]})

    result = total_histogram(students, bins=2)

    assert result["학생 수"].tolist() == [2, 2]
    assert result["학생 수"].sum() == len(students)
