import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for


def create_app(test_config=None):
    app = Flask(__name__)

    app.config["DATABASE"] = os.environ.get(
        "DATABASE_PATH", "students.db"
    )

    if test_config:
        app.config.update(test_config)

    def get_db():
        conn = sqlite3.connect(app.config["DATABASE"])
        conn.row_factory = sqlite3.Row
        return conn

    def init_db():
        conn = get_db()
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                enrollment TEXT NOT NULL,
                email TEXT NOT NULL,
                department TEXT NOT NULL,
                semester INTEGER NOT NULL
            )
        """)
        conn.commit()
        conn.close()

    init_db()

    @app.route("/")
    def index():
        conn = get_db()
        students = conn.execute(
            "SELECT * FROM students ORDER BY id DESC"
        ).fetchall()
        conn.close()

        return render_template(
            "index.html", students=students
        )

    @app.route("/add", methods=["POST"])
    def add_student():
        conn = get_db()

        conn.execute("""
            INSERT INTO students
            (name, enrollment, email, department, semester)
            VALUES (?, ?, ?, ?, ?)
        """, (
            request.form["name"],
            request.form["enrollment"],
            request.form["email"],
            request.form["department"],
            request.form["semester"]
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("index"))

    @app.route("/edit/<int:student_id>", methods=["GET", "POST"])
    def edit_student(student_id):
        conn = get_db()

        if request.method == "POST":
            conn.execute("""
                UPDATE students
                SET name=?, enrollment=?, email=?,
                    department=?, semester=?
                WHERE id=?
            """, (
                request.form["name"],
                request.form["enrollment"],
                request.form["email"],
                request.form["department"],
                request.form["semester"],
                student_id
            ))

            conn.commit()
            conn.close()

            return redirect(url_for("index"))

        student = conn.execute(
            "SELECT * FROM students WHERE id=?",
            (student_id,)
        ).fetchone()

        conn.close()

        if student is None:
            return "Student not found", 404

        return render_template(
            "edit.html", student=student
        )

    @app.route("/delete/<int:student_id>", methods=["POST"])
    def delete_student(student_id):
        conn = get_db()

        conn.execute(
            "DELETE FROM students WHERE id=?",
            (student_id,)
        )

        conn.commit()
        conn.close()

        return redirect(url_for("index"))

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000)
