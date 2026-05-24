"""Подсчёт баллов и формирование аналитических полей."""

from __future__ import annotations

from config import (
    ADMIN_SYNDROME_NO,
    ADMIN_SYNDROME_YES,
    BLOCK_SYMPTOM_THRESHOLD,
    BLOCK_TITLES,
    EXPORT_HAS_SIGNS,
    EXPORT_NO_SIGNS,
    MSG_HAS_BURNOUT,
    MSG_NO_BURNOUT,
    NUM_BLOCKS,
    NUM_QUESTIONS,
    QUESTION_META,
    QUESTION_TEXTS,
    TOTAL_BURNOUT_THRESHOLD,
)


def flatten_questions() -> list[dict]:
    """
    Список из 84 вопросов в порядке номеров 1..84.
    Каждый элемент: number, block, block_title, text, points, score_on_yes.
    """
    items: list[dict] = []
    for n in range(1, NUM_QUESTIONS + 1):
        m = QUESTION_META[n]
        items.append(
            {
                "number": n,
                "block": m["block"],
                "block_title": m["block_title"],
                "text": QUESTION_TEXTS[n - 1],
                "points": m["points"],
                "score_on_yes": m["score_on_yes"],
            }
        )
    return items


def score_answer(question_number: int, answer_yes: bool) -> int:
    m = QUESTION_META[question_number]
    if m["score_on_yes"]:
        return m["points"] if answer_yes else 0
    return 0 if answer_yes else m["points"]


def calculate_results(answers: list[bool | None]) -> dict:
    """
    answers: 84 ответа (True=да, False=нет) в порядке вопросов 1..84.
    """
    block_scores = {i: 0 for i in range(1, NUM_BLOCKS + 1)}

    for i in range(NUM_QUESTIONS):
        q_num = i + 1
        ans = answers[i]
        if ans is None:
            continue
        block_num = QUESTION_META[q_num]["block"]
        block_scores[block_num] += score_answer(q_num, ans)

    total = sum(block_scores.values())

    blocks_over_20 = [
        f"Блок {b} ({BLOCK_TITLES[b]})"
        for b in range(1, NUM_BLOCKS + 1)
        if block_scores[b] > BLOCK_SYMPTOM_THRESHOLD
    ]

    if blocks_over_20:
        col16 = "Обнаружены симптомы выгорания по блокам"
        col17 = "; ".join(blocks_over_20)
    else:
        col16 = "Симптомы выгорания по блокам не выявлены"
        col17 = "—"

    if total > TOTAL_BURNOUT_THRESHOLD:
        col18 = ADMIN_SYNDROME_YES
        col19 = MSG_HAS_BURNOUT
        export_signs = EXPORT_HAS_SIGNS
    else:
        col18 = ADMIN_SYNDROME_NO
        col19 = MSG_NO_BURNOUT
        export_signs = EXPORT_NO_SIGNS

    result: dict = {
        "total": total,
        "burnout_symptoms_summary": col16,
        "burnout_symptoms_blocks": col17,
        "general_index": col18,
        "participant_message": col19,
        "export_signs": export_signs,
    }
    for b in range(1, NUM_BLOCKS + 1):
        result[f"block{b}"] = block_scores[b]
    return result
