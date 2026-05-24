"""Проверка логики подсчёта (84 вопроса, 12 блоков)."""

from config import NUM_QUESTIONS, QUESTION_META
from scoring import calculate_results, flatten_questions, score_answer


def test_meta_complete():
    assert len(flatten_questions()) == NUM_QUESTIONS
    assert len(QUESTION_META) == NUM_QUESTIONS


def test_block1_yes_scores():
    assert score_answer(1, True) == 2
    assert score_answer(1, False) == 0
    assert score_answer(37, False) == 3
    assert score_answer(37, True) == 0


def test_all_no():
    answers = [False] * NUM_QUESTIONS
    r = calculate_results(answers)
    assert r["block2"] > 0  # вопросы с минусом в блоке 2
    assert "total" in r
    assert r["export_signs"]


if __name__ == "__main__":
    test_meta_complete()
    test_block1_yes_scores()
    test_all_no()
    print("OK")
