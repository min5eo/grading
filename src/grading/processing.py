from __future__ import annotations

import pandas as pd

REQUIRED_COLUMNS = ["sid", "name", "dept", "mid", "fin", "absent", "hw"]
SCORE_LIMITS = {"mid": (0, 40), "fin": (0, 40), "hw": (0, 10)}


def calculate_grades(scores: pd.DataFrame) -> pd.DataFrame:
    """Validate raw scores and calculate attendance, totals, rank, and grades."""
    missing = [column for column in REQUIRED_COLUMNS if column not in scores.columns]
    if missing:
        raise ValueError(f"필수 열이 없습니다: {', '.join(missing)}")

    result = scores.loc[:, REQUIRED_COLUMNS].copy()
    for column in ("sid", "name", "dept"):
        result[column] = result[column].fillna("").astype(str).str.strip()
        if result[column].eq("").any():
            raise ValueError(f"{column} 값은 비어 있을 수 없습니다.")

    if result["sid"].duplicated().any():
        raise ValueError("sid 학번은 중복될 수 없습니다.")

    for column, (minimum, maximum) in SCORE_LIMITS.items():
        result[column] = pd.to_numeric(result[column], errors="coerce")
        if result[column].isna().any() or not result[column].between(minimum, maximum).all():
            raise ValueError(f"{column} 점수는 {minimum}~{maximum} 범위의 숫자여야 합니다.")

    result["absent"] = pd.to_numeric(result["absent"], errors="coerce")
    if (
        result["absent"].isna().any()
        or (result["absent"] < 0).any()
        or (result["absent"] % 1 != 0).any()
    ):
        raise ValueError("absent 결석 횟수는 0 이상의 정수여야 합니다.")
    result["absent"] = result["absent"].astype(int)

    result["att"] = result["absent"].map(
        lambda count: 10 if count <= 1 else 8 if count <= 3 else 6 if count <= 5 else 0
    )
    result["total"] = result["mid"] + result["fin"] + result["att"] + result["hw"]
    result["rank"] = result["total"].rank(method="min", ascending=False).astype(int)

    cohort_size = len(result)
    a_cutoff = max(1, int(cohort_size * 0.30)) if cohort_size else 0
    b_cutoff = max(a_cutoff, int(cohort_size * 0.70))
    c_cutoff = max(b_cutoff, int(cohort_size * 0.95))
    result["grade"] = "F"
    result.loc[result["rank"].le(c_cutoff), "grade"] = "C"
    result.loc[result["rank"].le(b_cutoff), "grade"] = "B"
    result.loc[result["rank"].le(a_cutoff), "grade"] = "A"
    forced_f = result["att"].eq(0) | result["hw"].eq(0)
    result.loc[forced_f, "grade"] = "F"

    return result.sort_values(["rank", "sid"], kind="stable").reset_index(drop=True)
