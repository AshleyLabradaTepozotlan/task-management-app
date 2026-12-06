# Taskflow — Task Management Application

A beginner-friendly full-stack task management app built with Python, Flask, SQLite, HTML, and CSS.

## Features

- Create, edit, and delete tasks
- Mark tasks as completed or reopen them
- Set priority, status, and due date
- Search tasks by title or description
- Filter tasks by status
- View task summary counts
- Store tasks in a local SQLite database

## Tech stack

- **Python** — application logic
- **Flask** — web framework and routes
- **SQLite** — persistent database
- **HTML/Jinja** — page structure and templates
- **CSS** — responsive styling

## Run locally

1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Create and activate a virtual environment:

   **Windows (PowerShell):**
   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   **macOS/Linux:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Start the app:

   ```bash
   python app.py
   ```

6. Open http://127.0.0.1:5000 in your browser.

The database file (`tasks.db`) is created automatically when the app starts. It is intentionally excluded from Git.

## Project structure

```text
task-management-app/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── static/
│   └── style.css
└── templates/
    ├── base.html
    ├── index.html
    └── task_form.html
```

## Engineering notes

- SQL queries use parameterized values rather than inserting user input directly into SQL strings.
- The application validates required fields and allowed status/priority values on the server.
- Jinja templates escape displayed user-provided text by default.
- The SQLite database is stored locally and created automatically.

## Future improvements

- Add user accounts and authentication
- Add automated tests
- Add pagination for large task lists
- Add a REST API
- Deploy the application online

## Learning goals

This project demonstrates CRUD operations (Create, Read, Update, Delete), routing, form handling, server-side validation, SQL queries, and the separation of application logic, templates, and styles.
