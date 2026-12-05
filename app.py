import os
import re
import sqlite3
from contextlib import closing

from flask import Flask, abort, redirect, render_template, request, url_for


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["DATABASE"] = os.environ.get("DATABASE_PATH", "students.db")

    if test_config:
        app.config.update(test_config)

    def get_db():
        conn = sqlite3.connect(app.config["DATABASE"])
        conn.row_factory = sqlite3.Row
        return conn

    def student_form_values():
        name = request.form.get("name", "").strip()
        enrollment = request.form.get("enrollment", "").strip()
        email = request.form.get("email", "").strip()
        department = request.form.get("department", "").strip()
        semester = request.form.get("semester", type=int)

        if not all((name, enrollment, email, department)):
            abort(
                400, description="Name, enrollment, email, and department are required."
            )
        if re.fullmatch(r"[^@\s]+@[^@\s]+", email) is None:
            abort(400, description="Enter a valid email address.")
        if semester is None or not 1 <= semester <= 8:
            abort(400, description="Semester must be a whole number from 1 to 8.")

        return name, enrollment, email, department, semester

    with closing(get_db()) as conn, conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                enrollment TEXT NOT NULL,
                email TEXT NOT NULL,
                department TEXT NOT NULL,
                semester INTEGER NOT NULL
            )
            """
        )

    @app.route("/")
    def index():
        search = request.args.get("search", "").strip()
        with closing(get_db()) as conn:
            if search:
                # Keep the filtered rows and total count on the same snapshot.
                conn.execute("BEGIN")
                keyword = (
                    search.replace("!", "!!").replace("%", "!%").replace("_", "!_")
                )
                pattern = f"%{keyword}%"
                students = conn.execute(
                    """
                    SELECT * FROM students
                    WHERE name LIKE ? ESCAPE '!'
                       OR enrollment LIKE ? ESCAPE '!'
                       OR department LIKE ? ESCAPE '!'
                    ORDER BY id DESC
                    """,
                    (pattern, pattern, pattern),
                ).fetchall()
                total = conn.execute("SELECT COUNT(*) FROM students").fetchone()
                total_students = total[0]
            else:
                students = conn.execute(
                    "SELECT * FROM students ORDER BY id DESC"
                ).fetchall()
                total_students = len(students)

        return render_template(
            "index.html", students=students, search=search, total_students=total_students
        )

    @app.route("/add", methods=["POST"])
    def add_student():
        values = student_form_values()
        with closing(get_db()) as conn, conn:
            conn.execute(
                """
                INSERT INTO students (name, enrollment, email, department, semester)
                VALUES (?, ?, ?, ?, ?)
                """,
                values,
            )

        return redirect(url_for("index"))

    @app.route("/edit/<int:student_id>", methods=["GET", "POST"])
    def edit_student(student_id):
        if request.method == "POST":
            values = student_form_values()
            with closing(get_db()) as conn, conn:
                result = conn.execute(
                    """
                    UPDATE students
                    SET name=?, enrollment=?, email=?, department=?, semester=?
                    WHERE id=?
                    """,
                    (*values, student_id),
                )
                if result.rowcount == 0:
                    abort(404, description="Student not found")

            return redirect(url_for("index"))

        with closing(get_db()) as conn:
            student = conn.execute(
                "SELECT * FROM students WHERE id=?", (student_id,)
            ).fetchone()

        if student is None:
            abort(404, description="Student not found")

        return render_template("edit.html", student=student)

    @app.route("/delete/<int:student_id>", methods=["POST"])
    def delete_student(student_id):
        with closing(get_db()) as conn, conn:
            result = conn.execute("DELETE FROM students WHERE id=?", (student_id,))
            if result.rowcount == 0:
                abort(404, description="Student not found")

        return redirect(url_for("index"))

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000)
