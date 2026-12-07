from __future__ import annotations

import json
import os
from collections.abc import Mapping
from random import choice
from urllib.request import Request, urlopen

API_URL = "https://factchat-cloud.mindlogic.ai/v1/gateway/responses"
MODEL = "gpt-6-luna"
_SCORE_FIELDS = ("total", "mid", "fin", "att", "hw")
_ENCOURAGEMENT_ANGLES = (
    "노력과 꾸준함 인정",
    "다음에 시도할 작은 학습 목표 제안",
    "잘한 부분을 찾아 자신감 북돋기",
    "점수에서 보이는 성장 가능성 강조",
    "실수를 배움의 기회로 바라보기",
)


def generate_encouragement(grade: str, scores: Mapping[str, int | float | str], fallback: str) -> str:
    """Generate a fresh encouragement message using score data only."""
    api_key = os.getenv("FACTCHAT_API_KEY")
    if not api_key:
        return fallback

    safe_scores = {field: scores[field] for field in _SCORE_FIELDS if field in scores}
    angle = choice(_ENCOURAGEMENT_ANGLES)
    prompt = (
        "한국어로 학생에게 짧고 따뜻한 맞춤형 격려 메시지 한 문장을 작성하세요. "
        "등급과 점수를 고려하되 결과를 비난하지 말고 다음에 시도할 구체적인 방향을 응원하세요. "
        "이전 문구를 반복하지 않는 새로운 표현을 사용하세요. 입력된 성적 정보만 활용하세요.\n"
        f"응원 관점: {angle}\n등급: {grade}\n성적: {json.dumps(safe_scores, ensure_ascii=False)}"
    )
    payload = json.dumps(
        {
            "model": MODEL,
            "input": prompt,
            "instructions": "격려 메시지 본문만 출력하세요. 개인정보를 요청하거나 추측하지 마세요.",
            "temperature": 1.0,
        }
    ).encode("utf-8")
    request = Request(
        API_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=15) as response:
            result = json.loads(response.read())
        message = "".join(
            item.get("text", "")
            for output in result.get("output", [])
            for item in output.get("content", [])
            if item.get("type") == "output_text"
        ).strip()
        return message or fallback
    except Exception:
        return fallback
