from skill_radar.evaluate import load_labels, score


def test_perfect_match():
    truth = {"a": {"python", "sql"}}
    assert score(truth, {"a": {"python", "sql"}}) == {"precision": 1.0, "recall": 1.0, "f1": 1.0}


def test_half_right():
    result = score({"a": {"python", "sql"}}, {"a": {"python", "java"}})
    assert result == {"precision": 0.5, "recall": 0.5, "f1": 0.5}


def test_missing_prediction_counts_as_misses():
    assert score({"a": {"python"}}, {}) == {"precision": 0.0, "recall": 0.0, "f1": 0.0}


def test_load_labels(tmp_path):
    csv_file = tmp_path / "labels.csv"
    csv_file.write_text("slug,skills\njob-1,Python; SQL\njob-2,\n", encoding="utf-8")
    assert load_labels(csv_file) == {"job-1": {"python", "sql"}, "job-2": set()}
