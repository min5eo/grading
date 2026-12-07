import pandas as pd
import pytest

from grading.data_io import load_scores
from grading.storage import find_students, get_student, initialize_database, save_students
from grading.processing import calculate_grades


def test_loads_csv_without_losing_leading_zero_in_student_id(tmp_path) -> None:
    source = tmp_path / "scr.csv"
    source.write_text(
        "sid,name,dept,mid,fin,absent,hw\n00123,가상학생,컴퓨터,30,35,1,9\n",
        encoding="utf-8-sig",
    )

    result = load_scores(source)

    assert result.loc[0, "sid"] == "00123"


def test_loads_excel_file(tmp_path) -> None:
    source = tmp_path / "scr.xlsx"
    pd.DataFrame(
        [{"sid": "00007", "name": "가상학생", "dept": "컴퓨터", "mid": 30, "fin": 35, "absent": 1, "hw": 9}]
    ).to_excel(source, index=False)

    assert load_scores(source).loc[0, "sid"] == "00007"


def test_rejects_unsupported_input_extension(tmp_path) -> None:
    source = tmp_path / "scores.txt"
    source.write_text("not a supported data file", encoding="utf-8")

    with pytest.raises(ValueError, match="지원하지 않는"):
        load_scores(source)


def test_persists_every_calculated_student_field(tmp_path) -> None:
    database = tmp_path / "stat2030.db"
    initialize_database(database)
    calculated = calculate_grades(
        pd.DataFrame(
            [{"sid": "00007", "name": "가상학생", "dept": "컴퓨터", "mid": 30, "fin": 35, "absent": 1, "hw": 9}]
        )
    )
    save_students(calculated, database)

    student = get_student("00007", "가상학생", database)

    assert student is not None
    assert student == {
        "sid": "00007", "name": "가상학생", "dept": "컴퓨터", "mid": 30.0,
        "fin": 35.0, "absent": 1, "hw": 9.0, "att": 10, "total": 84.0,
        "rank": 1, "grade": "A",
    }


def test_finds_students_by_either_identifier_and_returns_same_name_matches(tmp_path) -> None:
    database = tmp_path / "students.db"
    initialize_database(database)
    scores = pd.DataFrame(
        [
            {"sid": "00001", "name": "동명이인", "dept": "컴퓨터", "mid": 30, "fin": 35, "absent": 1, "hw": 9},
            {"sid": "00002", "name": "동명이인", "dept": "수학", "mid": 25, "fin": 30, "absent": 1, "hw": 8},
        ]
    )
    save_students(calculate_grades(scores), database)

    by_sid = find_students("00001", "", database)
    by_name = find_students("", "동명이인", database)
    by_both = find_students("00002", "동명이인", database)

    assert by_sid["sid"].tolist() == ["00001"]
    assert by_name["sid"].tolist() == ["00001", "00002"]
    assert by_both["sid"].tolist() == ["00002"]
