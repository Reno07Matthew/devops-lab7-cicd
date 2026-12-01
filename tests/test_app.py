import pytest

from app.grading import calculate_result, get_grade, validate_marks
from app.main import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


# ---------- unit tests: grading logic ----------
@pytest.mark.parametrize(
    "marks, expected",
    [(95, "O"), (90, "O"), (85, "A+"), (72, "A"), (65, "B+"), (55, "B"), (40, "C"), (39.9, "F"), (0, "F")],
)
def test_get_grade(marks, expected):
    assert get_grade(marks) == expected


@pytest.mark.parametrize("bad", [-1, 101, "abc", None, True])
def test_validate_marks_rejects_bad_input(bad):
    with pytest.raises(ValueError):
        validate_marks(bad)


def test_calculate_result_pass():
    res = calculate_result([80, 90, 70])
    assert res["total"] == 240
    assert res["percentage"] == 80.0
    assert res["grade"] == "A+"
    assert res["status"] == "PASS"


def test_calculate_result_fails_if_any_subject_below_40():
    res = calculate_result([95, 90, 35])
    assert res["status"] == "FAIL"
    assert res["grade"] == "F"


def test_calculate_result_empty_list():
    with pytest.raises(ValueError):
        calculate_result([])


# ---------- integration tests: HTTP endpoints ----------
def test_index(client):
    res = client.get("/")
    assert res.status_code == 200
    assert res.get_json()["app"] == "Student Grade API"


def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json()["status"] == "UP"


def test_grade_endpoint(client):
    res = client.get("/api/grade/86")
    assert res.status_code == 200
    assert res.get_json()["grade"] == "A+"


def test_grade_endpoint_invalid(client):
    res = client.get("/api/grade/150")
    assert res.status_code == 400


def test_result_endpoint(client):
    res = client.post("/api/result", json={"name": "Reno", "marks": [88, 92, 79]})
    body = res.get_json()
    assert res.status_code == 200
    assert body["name"] == "Reno"
    assert body["grade"] == "A+"


def test_result_endpoint_bad_payload(client):
    res = client.post("/api/result", json={"marks": "not-a-list"})
    assert res.status_code == 400
