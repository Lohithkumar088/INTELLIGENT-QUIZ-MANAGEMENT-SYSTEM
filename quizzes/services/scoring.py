"""Pure scoring helpers shared by quiz submissions and tests."""


def answers_match(submitted_answer: str, correct_answer: str) -> bool:
    """Compare answers without treating capitalization or surrounding spaces as significant."""
    return submitted_answer.strip().casefold() == correct_answer.strip().casefold()


def calculate_score(correct_count: int, total_questions: int) -> float:
    """Return the percentage score, using zero for an empty quiz."""
    if total_questions <= 0:
        return 0.0
    return (correct_count / total_questions) * 100
