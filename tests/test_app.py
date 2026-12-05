import pytest
import sqlite3
from app import create_app


@pytest.fixture
def app(tmp_path):
    database = tmp_path / "test_students.db"

    application = create_app({
        "TESTING": True,
        "DATABASE": str(database)
    })

    return application


@pytest.fixture
def client(app):
    return app.test_client()


def add_sample_student(client):
    return client.post("/add", data={
        "name": "Ahmed Ali",
        "enrollment": "SE-001",
        "email": "ahmed@example.com",
        "department": "Software Engineering",
        "semester": 7
    }, follow_redirects=True)


def get_students(app):
    with sqlite3.connect(app.config["DATABASE"]) as conn:
        conn.row_factory = sqlite3.Row
        return conn.execute(
            "SELECT * FROM students"
        ).fetchall()


def test_homepage(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"Student Management System" in response.data


def test_add_student(client, app):
    response = add_sample_student(client)
    students = get_students(app)

    assert response.status_code == 200
    assert len(students) == 1
    assert students[0]["name"] == "Ahmed Ali"
    assert students[0]["enrollment"] == "SE-001"


def test_view_students(client):
    add_sample_student(client)

    response = client.get("/")

    assert response.status_code == 200
    assert b"Ahmed Ali" in response.data
    assert b"SE-001" in response.data


def test_update_student(client, app):
    add_sample_student(client)
    student_id = get_students(app)[0]["id"]

    response = client.post(
        f"/edit/{student_id}",
        data={
            "name": "Ahmed Ali",
            "enrollment": "SE-001",
            "email": "ahmed@example.com",
            "department": "Software Engineering",
            "semester": 8
        },
        follow_redirects=True
    )

    students = get_students(app)

    assert response.status_code == 200
    assert students[0]["semester"] == 8


def test_delete_student(client, app):
    add_sample_student(client)
    student_id = get_students(app)[0]["id"]

    response = client.post(
        f"/delete/{student_id}",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert len(get_students(app)) == 0


def test_search_student(client):
    add_sample_student(client)

    client.post("/add", data={
        "name": "Sara Khan",
        "enrollment": "SE-002",
        "email": "sara@example.com",
        "department": "Computer Science",
        "semester": 6
    })

    response = client.get("/?search=Ahmed")

    assert response.status_code == 200
    assert b"Ahmed Ali" in response.data
    assert b"Sara Khan" not in response.data