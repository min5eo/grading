import json
from pathlib import Path

from streamlit.testing.v1 import AppTest


APP = Path(__file__).resolve().parents[1] / "app.py"


def test_lookup_by_student_id_shows_a_single_row_and_completion_clears_inputs() -> None:
    app = AppTest.from_file(str(APP)).run()

    app.text_input[0].set_value("20260002")
    app.button[0].click().run()

    assert not app.exception
    assert len(app.dataframe) == 1
    assert app.dataframe[0].value.iloc[0]["학번"] == "20260002"

    app.button[1].click().run()

    assert app.session_state["sid_input"] == ""
    assert app.session_state["name_input"] == ""
    assert app.session_state["search_result"] is None


def test_lookup_by_name_and_grade_chart_show_expected_information() -> None:
    app = AppTest.from_file(str(APP)).run()

    charts = app.get("vega_lite_chart")
    assert len(charts) == 2
    grade_chart_spec = json.dumps(json.loads(charts[0].proto.spec), ensure_ascii=False)
    assert "학생 수" in grade_chart_spec
    assert "비율 (%)" in grade_chart_spec
    assert "표시" in grade_chart_spec

    app.text_input[1].set_value("김서연")
    app.button[0].click().run()

    assert not app.exception
    assert len(app.dataframe) == 1
    assert app.dataframe[0].value.iloc[0]["이름"] == "김서연"
