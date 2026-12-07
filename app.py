from __future__ import annotations

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from grading.data_io import load_scores
from grading.encouragement import generate_encouragement
from grading.processing import calculate_grades
from grading.storage import find_students, get_students, initialize_database, save_students
from grading.visualization import grade_distribution, total_histogram

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DB_PATH = ROOT / "stat2030.db"
INPUT_FILES = [DATA_DIR / "scr.csv", DATA_DIR / "scr.xlsx", DATA_DIR / "scr.xls"]
load_dotenv(ROOT / ".env")
ENCOURAGEMENT = {
    "A": ("🎉 훌륭한 성취예요! 꾸준한 노력의 결과를 축하합니다. 지금의 좋은 흐름을 이어 가세요!", "success"),
    "B": ("👏 탄탄한 결과예요. 지금까지의 노력을 바탕으로 한 걸음 더 성장할 수 있어요!", "success"),
    "C": ("🌱 지금까지 쌓은 기초가 있어요. 작은 목표부터 차근차근 도전하면 더 좋아질 거예요!", "info"),
    "F": ("💪 한 번의 성적이 여러분의 가능성을 정하지 않아요. 부족했던 부분을 살펴보고 다음 기회에 다시 도전해 봐요!", "info"),
}


def initialize_app_data() -> tuple[str | None, str | None]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    initialize_database(DB_PATH)
    source = next((candidate for candidate in INPUT_FILES if candidate.exists()), None)
    if source is None:
        return None, None
    try:
        calculated = calculate_grades(load_scores(source))
        save_students(calculated, DB_PATH)
    except (OSError, ValueError, pd.errors.ParserError, ImportError) as exc:
        return source.name, str(exc)
    return source.name, None


def search_student() -> None:
    sid = st.session_state.get("sid_input", "")
    name = st.session_state.get("name_input", "")
    if not sid.strip() and not name.strip():
        st.session_state["search_result"] = []
        st.session_state["search_error"] = "학번 또는 이름을 입력해 주세요."
        return
    matches = find_students(sid, name, DB_PATH).to_dict("records")
    st.session_state["search_result"] = matches
    st.session_state["search_error"] = (
        "" if matches else "일치하는 학생을 찾지 못했습니다. 학번과 이름을 확인해 주세요."
    )


def reset_search() -> None:
    st.session_state["sid_input"] = ""
    st.session_state["name_input"] = ""
    st.session_state["search_result"] = None
    st.session_state["search_error"] = ""


st.set_page_config(page_title="학생 성적 조회", page_icon="📊", layout="wide")
st.title("📊 학생 성적 조회")
st.caption("성적을 확인하고, 다음 목표를 향한 응원 메시지도 받아 보세요.")

if "_data_loaded" not in st.session_state:
    source_name, startup_error = initialize_app_data()
    st.session_state["_data_loaded"] = True
    st.session_state["source_name"] = source_name
    st.session_state["startup_error"] = startup_error

if st.session_state.get("startup_error"):
    st.error(f"{st.session_state['source_name']} 파일을 처리하지 못했습니다: {st.session_state['startup_error']}")
    st.info("파일의 열 이름과 점수 범위를 확인한 뒤 Streamlit을 다시 시작해 주세요.")
else:
    if st.session_state.get("source_name"):
        st.caption(f"입력 파일: data/{st.session_state['source_name']} (이 파일의 내용으로 데이터베이스를 갱신했습니다.)")

    students = get_students(DB_PATH)
    if students.empty:
        st.info("등록된 성적 데이터가 없습니다. data/scr.csv, data/scr.xls 또는 data/scr.xlsx 파일을 등록한 뒤 앱을 다시 시작해 주세요.")
        st.code("sid,name,dept,mid,fin,absent,hw\n20240001,홍길동,컴퓨터공학과,35,38,1,9", language="csv")
    else:
        left, right = st.columns(2)
        with left:
            st.subheader("등급별 분포")
            distribution = grade_distribution(students)
            bars = alt.Chart(distribution).mark_bar().encode(
                x=alt.X("등급:N", sort=["A", "B", "C", "F"], title="등급"),
                y=alt.Y("학생 수:Q", title="학생 수"),
                tooltip=["등급", "학생 수", "비율 (%)"],
            )
            labels = alt.Chart(distribution).mark_text(dy=-8).encode(
                x=alt.X("등급:N", sort=["A", "B", "C", "F"]),
                y=alt.Y("학생 수:Q"),
                text="표시:N",
            )
            st.altair_chart((bars + labels).properties(height=300), width="stretch")
        with right:
            st.subheader("총점 분포")
            histogram = total_histogram(students)
            st.bar_chart(histogram, x="총점 구간", y="학생 수")
        st.caption("출석점수 또는 과제점수가 0점인 학생은 비율과 관계없이 F입니다. 강제 F 때문에 등급별 실제 비율은 목표 구간과 달라질 수 있습니다.")

    st.divider()
    st.subheader("학생 성적 조회")
    query_left, query_right = st.columns(2)
    with query_left:
        st.text_input("학번", key="sid_input")
    with query_right:
        st.text_input("이름", key="name_input")
    st.button("성적 조회", on_click=search_student, type="primary")

    if st.session_state.get("search_error"):
        st.warning(st.session_state["search_error"])
    results = st.session_state.get("search_result", [])
    if results:
        if len(results) == 1:
            st.subheader(f"{results[0]['name']} 학생의 성적")
        else:
            st.subheader(f"이름이 같은 학생 {len(results)}명의 성적 (학번으로 구분)")
        details = pd.DataFrame(
            [
                {
                    "학번": result["sid"],
                    "이름": result["name"],
                    "중간": result["mid"],
                    "기말": result["fin"],
                    "출석": result["att"],
                    "과제": result["hw"],
                    "총점": result["total"],
                    "순위": result["rank"],
                    "등급": result["grade"],
                }
                for result in results
            ]
        )
        st.dataframe(details, hide_index=True, width="stretch")
        if len(results) == 1:
            grade = results[0]["grade"]
            fallback, style = ENCOURAGEMENT[grade]
            message = generate_encouragement(
                grade,
                {
                    "total": results[0]["total"],
                    "mid": results[0]["mid"],
                    "fin": results[0]["fin"],
                    "att": results[0]["att"],
                    "hw": results[0]["hw"],
                },
                fallback,
            )
            getattr(st, style)(message)
        st.button("조회 완료", on_click=reset_search)
