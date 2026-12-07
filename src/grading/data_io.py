from __future__ import annotations

from pathlib import Path

import pandas as pd

SUPPORTED_EXTENSIONS = {".csv", ".xls", ".xlsx"}


def load_scores(path: str | Path) -> pd.DataFrame:
    """Read a supported score file while treating student IDs as text."""
    source = Path(path)
    suffix = source.suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError("지원하지 않는 파일 형식입니다. CSV, XLS, XLSX만 사용할 수 있습니다.")
    if suffix == ".csv":
        return pd.read_csv(source, dtype={"sid": "string"}, encoding="utf-8-sig")
    return pd.read_excel(source, dtype={"sid": "string"})
