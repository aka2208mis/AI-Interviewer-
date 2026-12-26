from backend.services.scoring import calculate_score, average_ratings, score_label


def test_example_score():
    criteria = {"knowledge": 7, "relevance": 8, "evidence": 6, "communication": 8}
    assert calculate_score(criteria, 12, 12) == 72


def test_all_zero_score():
    criteria = {"knowledge": 0, "relevance": 0, "evidence": 0, "communication": 0}
    assert calculate_score(criteria, 12, 12) == 0


def test_all_ten_score():
    criteria = {"knowledge": 10, "relevance": 10, "evidence": 10, "communication": 10}
    assert calculate_score(criteria, 12, 12) == 100


def test_fewer_than_two_questions_has_no_score():
    assert calculate_score({"knowledge": 10, "relevance": 10, "evidence": 10, "communication": 10}, 1, 12) is None


def test_average_ratings():
    items = [
        {"ratings": {"knowledge": 8, "relevance": 6, "evidence": 4, "communication": 10}},
        {"ratings": {"knowledge": 6, "relevance": 8, "evidence": 6, "communication": 8}},
    ]
    result = average_ratings(items)
    assert result == {"knowledge": 7, "relevance": 7, "evidence": 5, "communication": 9}


def test_score_labels():
    assert score_label(85) == "Excellent"
    assert score_label(70) == "Strong"
    assert score_label(50) == "Developing"
