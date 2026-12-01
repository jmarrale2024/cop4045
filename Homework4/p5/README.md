# The Comment Board

A Flask application using Jinja2 templates and a local SQLite database. This directory is the assignment's `p5` directory.

## Run

From this directory, create an environment and install Flask:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5000 in your browser. Stop the server with Ctrl+C.

If Windows cannot run the `python` shortcut, use `py` or the full path to your installed Python for the first command. Python 3.9 or newer is required.

## Features

- `/` lets visitors enter a name, comment, and optional hashtags. It displays every saved comment in an HTML table, newest first.
- After a successful post, the name is saved in Flask's session and used in the greeting and next comment form. Changing the name in the form updates the session when the next comment is posted. This is a display name, not a login.
- Hashtags accept spaces or commas, with or without `#`. Hashtags inside the comment are also collected. Duplicate tags are removed without regard to case.
- `/search` accepts `q` (search text) and `author`. Every word/hashtag must match, and an optional author filter matches part of the author's name. Searches ignore case. Words match portions of comment text or hashtag text; terms beginning with `#` match complete hashtags. For example, `game #NBA` matches a comment containing `game` and tagged `#NBA`, but not one tagged only `#NBA2`.
- Empty search fields show all comments. Search results include the search form, the current filters, and a link back to the board. Clicking any hashtag searches for that tag.
- Each comment stores its author, text, hashtags, and UTC date/time in `instance/comments.sqlite3`. The database and session signing key are created automatically and persist across restarts.
- Form validation, escaped Jinja2 output, parameterized database inserts, and a session form token protect comment submissions. No JavaScript or external font services are needed.

The footer defaults to **Jacob**. To change it, set the `PROGRAM_AUTHOR` environment variable before starting the app, or change its default in `app.py`:

```powershell
$env:PROGRAM_AUTHOR = "Your Full Name"
.\.venv\Scripts\python.exe app.py
```

## Verify

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Tests use temporary databases and do not modify comments on your board. The application is intended for local use with Flask's development server.
