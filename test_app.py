import json

import pytest

import app as student_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    data_file = tmp_path / "students.json"
    data_file.write_text(
        json.dumps(
            [
                {"id": 1, "name": "Alice", "grade": 85},
                {"id": 2, "name": "Bob", "grade": 90},
            ]
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(student_app, "DATA_FILE", data_file)
    student_app.students, student_app.next_student_id = student_app.load_state()
    student_app.app.config.update(TESTING=True)

    with student_app.app.test_client() as test_client:
        yield test_client


def test_add_student_assigns_unique_persistent_id_and_recalculates_stats(client):
    response = client.post(
        "/", data={"name": "Charlie", "grade": "88"}, follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Charlie" in response.data
    assert b"Registered students: 3" in response.data
    assert b"Average grade: 87.67" in response.data
    assert student_app.students[-1] == {
        "id": 3,
        "name": "Charlie",
        "grade": 88,
    }


def test_delete_uses_post_and_recalculates_all_statistics(client):
    page = client.get("/")
    assert b'method="post"' in page.data
    assert b"Average grade: 87.5" in page.data
    assert b"Registered students: 2" in page.data

    response = client.post(
        "/students/2/delete", follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Average grade: 85.0" in response.data
    assert b"Alice (85)" in response.data
    assert b"Registered students: 1" in response.data
    assert client.get("/students/1/delete").status_code == 405


def test_deleted_ids_are_not_reused_after_reload(client, monkeypatch):
    client.post("/", data={"name": "Charlie", "grade": "88"})
    assert student_app.students[-1]["id"] == 3

    client.post("/students/3/delete")
    student_app.students, student_app.next_student_id = student_app.load_state()
    client.post("/", data={"name": "Diana", "grade": "92"})

    assert student_app.students[-1]["id"] == 4


@pytest.mark.parametrize(
    ("name", "grade", "message"),
    [
        ("", "90", b"Student name is required."),
        ("Diana", "A", b"Grade must be an integer."),
    ],
)
def test_invalid_student_data_is_rejected(client, name, grade, message):
    response = client.post("/", data={"name": name, "grade": grade})

    assert response.status_code == 400
    assert message in response.data
