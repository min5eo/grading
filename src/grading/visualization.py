from __future__ import annotations

import numpy as np
import pandas as pd

GRADES = ["A", "B", "C", "F"]


def grade_distribution(students: pd.DataFrame) -> pd.DataFrame:
    """Return grade counts, percentages, and compact chart labels."""
    counts = students["grade"].value_counts().reindex(GRADES, fill_value=0)
    total = len(students)
    percentages = counts.mul(100 / total) if total else counts.astype(float)
    return pd.DataFrame(
        {
            "등급": GRADES,
            "학생 수": counts.to_numpy(),
            "비율 (%)": percentages.to_numpy(),
            "표시": [
                f"{count}명 ({percentage:.1f}%)"
                for count, percentage in zip(counts, percentages, strict=True)
            ],
        }
    )


def total_histogram(students: pd.DataFrame, bins: int = 10) -> pd.DataFrame:
    """Count every total score once, preserving empty score intervals."""
    totals = students["total"]
    if totals.empty:
        return pd.DataFrame(columns=["총점 구간", "학생 수"])

    counts, edges = np.histogram(totals.to_numpy(dtype=float), bins=bins)
    if int(counts.sum()) != len(totals):
        raise ValueError("총점 히스토그램에서 집계되지 않은 학생이 있습니다.")
    labels = [
        f"{'[' if index == 0 else '('}{edges[index]:.1f}, {edges[index + 1]:.1f}]"
        for index in range(len(counts))
    ]
    return pd.DataFrame(
        {"총점 구간": labels, "학생 수": counts}
    )
