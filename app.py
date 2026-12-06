from datetime import date
from pathlib import Path
import sqlite3

from flask import Flask, abort, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = "change-this-before-deploying"

DATABASE = Path(__file__).with_name("tasks.db")
PRIORITIES = {"Low", "Medium", "High"}
STATUSES = {"To do", "In progress", "Completed"}


def get_db_connection():
    """Open a database connection and return rows by column name."""
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    """Create the tasks table the first time the application runs."""
    with get_db_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                priority TEXT NOT NULL DEFAULT 'Medium',
                status TEXT NOT NULL DEFAULT 'To do',
                due_date TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def read_task_form():
    """Read and validate task fields from a submitted form."""
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    priority = request.form.get("priority", "Medium")
    status = request.form.get("status", "To do")
    due_date = request.form.get("due_date", "").strip() or None

    errors = []
    if not title:
        errors.append("Please enter a task title.")
    if len(title) > 100:
        errors.append("Task titles must be 100 characters or fewer.")
    if priority not in PRIORITIES:
        errors.append("Please choose a valid priority.")
    if status not in STATUSES:
        errors.append("Please choose a valid status.")

    if due_date:
        try:
            date.fromisoformat(due_date)
        except ValueError:
            errors.append("Please enter a valid due date.")

    return {
        "title": title,
        "description": description,
        "priority": priority,
        "status": status,
        "due_date": due_date,
    }, errors


@app.route("/")
def index():
    selected_status = request.args.get("status", "All")
    search_term = request.args.get("q", "").strip()

    query = "SELECT * FROM tasks WHERE 1 = 1"
    parameters = []

    if selected_status in STATUSES:
        query += " AND status = ?"
        parameters.append(selected_status)

    if search_term:
        query += " AND (title LIKE ? OR description LIKE ?)"
        wildcard = f"%{search_term}%"
        parameters.extend([wildcard, wildcard])

    query += """
        ORDER BY
            CASE priority
                WHEN 'High' THEN 1
                WHEN 'Medium' THEN 2
                ELSE 3
            END,
            due_date IS NULL,
            due_date,
            created_at DESC
    """

    with get_db_connection() as connection:
        tasks = connection.execute(query, parameters).fetchall()
        counts = connection.execute(
            """
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END) AS completed,
                SUM(CASE WHEN status = 'In progress' THEN 1 ELSE 0 END) AS in_progress
            FROM tasks
            """
        ).fetchone()

    return render_template(
        "index.html",
        tasks=tasks,
        selected_status=selected_status,
        search_term=search_term,
        counts=counts,
    )


@app.route("/tasks/new", methods=["GET", "POST"])
def create_task():
    if request.method == "POST":
        task, errors = read_task_form()
        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("task_form.html", task=task, page_title="Add a task")

        with get_db_connection() as connection:
            connection.execute(
                """
                INSERT INTO tasks (title, description, priority, status, due_date)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    task["title"],
                    task["description"],
                    task["priority"],
                    task["status"],
                    task["due_date"],
                ),
            )

        flash("Task added successfully.", "success")
        return redirect(url_for("index"))

    return render_template("task_form.html", task={}, page_title="Add a task")


@app.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
def edit_task(task_id):
    with get_db_connection() as connection:
        existing_task = connection.execute(
            "SELECT * FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()

    if existing_task is None:
        abort(404)

    if request.method == "POST":
        task, errors = read_task_form()
        if errors:
            for error in errors:
                flash(error, "error")
            task["id"] = task_id
            return render_template("task_form.html", task=task, page_title="Edit task")

        with get_db_connection() as connection:
            connection.execute(
                """
                UPDATE tasks
                SET title = ?, description = ?, priority = ?, status = ?, due_date = ?
                WHERE id = ?
                """,
                (
                    task["title"],
                    task["description"],
                    task["priority"],
                    task["status"],
                    task["due_date"],
                    task_id,
                ),
            )

        flash("Task updated successfully.", "success")
        return redirect(url_for("index"))

    return render_template(
        "task_form.html", task=dict(existing_task), page_title="Edit task"
    )


@app.route("/tasks/<int:task_id>/complete", methods=["POST"])
def complete_task(task_id):
    with get_db_connection() as connection:
        task = connection.execute(
            "SELECT status FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()
        if task is None:
            abort(404)

        new_status = "To do" if task["status"] == "Completed" else "Completed"
        connection.execute(
            "UPDATE tasks SET status = ? WHERE id = ?", (new_status, task_id)
        )

    flash("Task status updated.", "success")
    return redirect(url_for("index"))


@app.route("/tasks/<int:task_id>/delete", methods=["POST"])
def delete_task(task_id):
    with get_db_connection() as connection:
        cursor = connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        if cursor.rowcount == 0:
            abort(404)

    flash("Task deleted.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    initialize_database()
    app.run(debug=True)
