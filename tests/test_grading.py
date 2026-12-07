import pandas as pd
import pytest

from grading.processing import calculate_grades


def test_calculates_attendance_total_rank_and_forced_f_grades() -> None:
    scores = pd.DataFrame(
        [
            {"sid": "s1", "name": "가상1", "dept": "컴퓨터", "mid": 40, "fin": 40, "absent": 0, "hw": 10},
            {"sid": "s2", "name": "가상2", "dept": "컴퓨터", "mid": 30, "fin": 30, "absent": 2, "hw": 8},
            {"sid": "s3", "name": "가상3", "dept": "컴퓨터", "mid": 20, "fin": 20, "absent": 4, "hw": 0},
            {"sid": "s4", "name": "가상4", "dept": "컴퓨터", "mid": 10, "fin": 10, "absent": 6, "hw": 5},
        ]
    )

    result = calculate_grades(scores).set_index("sid")

    assert result["att"].to_dict() == {"s1": 10, "s2": 8, "s3": 6, "s4": 0}
    assert result["total"].to_dict() == {"s1": 100, "s2": 76, "s3": 46, "s4": 25}
    assert result["rank"].to_dict() == {"s1": 1, "s2": 2, "s3": 3, "s4": 4}
    assert result.loc["s1", "grade"] == "A"
    assert result.loc["s2", "grade"] == "B"
    assert result.loc["s3", "grade"] == "F"
    assert result.loc["s4", "grade"] == "F"


def test_rejects_scores_outside_allowed_ranges() -> None:
    scores = pd.DataFrame(
        [{"sid": "s1", "name": "가상1", "dept": "컴퓨터", "mid": 41, "fin": 30, "absent": 0, "hw": 10}]
    )

    with pytest.raises(ValueError, match="mid"):
        calculate_grades(scores)


def test_uses_rank_bands_and_forced_f_precedes_the_percentage_bands() -> None:
    records = [
        {"sid": "top", "name": "가상1", "dept": "컴퓨터", "mid": 40, "fin": 40, "absent": 0, "hw": 0},
    ]
    records.extend(
        {
            "sid": f"s{index:02d}",
            "name": f"가상{index}",
            "dept": "컴퓨터",
            "mid": 31 - index,
            "fin": 30,
            "absent": 0,
            "hw": 10,
        }
        for index in range(1, 20)
    )

    result = calculate_grades(pd.DataFrame(records)).set_index("sid")

    assert result.loc["top", "rank"] == 1
    assert result.loc["top", "grade"] == "F"
    assert result.loc["s01", "grade"] == "A"
    assert result.loc["s06", "grade"] == "B"
    assert result.loc["s14", "grade"] == "C"
    assert result.loc["s19", "grade"] == "F"
