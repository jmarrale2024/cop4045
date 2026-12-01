"""A Flask and Jinja2 comment board with local SQLite storage."""

import os
import re
import secrets
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, current_app, flash, g, redirect, render_template, request, session, url_for


def get_db():
    """Reuse one database connection during each request."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def normalize_hashtags(value, comment):
    """Accept comma/space-separated tags and collect tags in the comment too."""
    tags = []
    seen = set()
    entered_tags = re.split(r"[\s,]+", value.strip()) if value.strip() else []
    inline_tags = re.findall(r"(?<!\w)#(\w+)", comment)
    for raw_tag in entered_tags + inline_tags:
        tag = raw_tag.removeprefix("#")
        if not re.fullmatch(r"\w{1,50}", tag):
            raise ValueError("Use letters, numbers, or underscores in hashtags (up to 50 characters each).")
        if tag.casefold() not in seen:
            tags.append("#" + tag)
            seen.add(tag.casefold())
    if len(tags) > 10:
        raise ValueError("Please use no more than 10 hashtags per comment.")
    return " ".join(tags)


def matches_search(comment, query, author):
    """Match every search item and an optional partial author name, ignoring case."""
    if author.casefold() not in comment["author"].casefold():
        return False
    terms = re.split(r"[\s,]+", query.casefold().strip())
    tags = comment["hashtags"].casefold().split()
    searchable_text = (comment["body"] + " " + comment["hashtags"]).casefold()
    return all(
        term in tags if term.startswith("#") else term in searchable_text
        for term in terms if term
    )


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        DATABASE=str(Path(app.instance_path) / "comments.sqlite3"),
        SECRET_KEY=os.environ.get("SECRET_KEY"),
        PROGRAM_AUTHOR=os.environ.get("PROGRAM_AUTHOR", "Jacob"),
        MAX_CONTENT_LENGTH=64 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if test_config:
        app.config.update(test_config)

    # Keep the signing key between restarts so existing sessions stay valid.
    if not app.config["SECRET_KEY"]:
        key_path = Path(app.instance_path) / "secret_key"
        key_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with key_path.open("x", encoding="utf-8") as key_file:
                key_file.write(secrets.token_hex(32))
        except FileExistsError:
            pass
        app.config["SECRET_KEY"] = key_path.read_text(encoding="utf-8").strip()

    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)

    @app.teardown_appcontext
    def close_db(error=None):
        connection = g.pop("db", None)
        if connection is not None:
            connection.close()

    with app.app_context():
        db = get_db()
        db.execute("""
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                author TEXT NOT NULL,
                body TEXT NOT NULL,
                hashtags TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            )
        """)
        db.commit()

    @app.template_filter("display_date")
    def display_date(value):
        return datetime.fromisoformat(value).strftime("%b %d, %Y · %I:%M %p UTC")

    @app.route("/", methods=["GET", "POST"])
    def index():
        session.setdefault("csrf_token", secrets.token_urlsafe(32))
        form = {"author": session.get("username", ""), "hashtags": "", "comment": ""}
        error = None
        status = 200

        if request.method == "POST":
            form = {field: request.form.get(field, "").strip() for field in form}
            if not secrets.compare_digest(
                request.form.get("csrf_token", "").encode(), session["csrf_token"].encode()
            ):
                error = "This form has expired. Please try sending your comment again."
            elif not 1 <= len(form["author"]) <= 80:
                error = "Please enter a name between 1 and 80 characters."
            elif not 1 <= len(form["comment"]) <= 4000:
                error = "Please enter a comment between 1 and 4,000 characters."
            else:
                try:
                    hashtags = normalize_hashtags(form["hashtags"], form["comment"])
                except ValueError as exc:
                    error = str(exc)

            if error:
                status = 400
            else:
                db = get_db()
                db.execute(
                    "INSERT INTO comments (author, body, hashtags, created_at) VALUES (?, ?, ?, ?)",
                    (form["author"], form["comment"], hashtags,
                     datetime.now(timezone.utc).isoformat(timespec="seconds")),
                )
                db.commit()
                session["username"] = form["author"]
                flash("Your comment is on the board. Thanks for joining in!")
                return redirect(url_for("index"), code=303)

        comments = get_db().execute("SELECT * FROM comments ORDER BY id DESC").fetchall()
        return render_template(
            "index.html", comments=comments, form=form, error=error, query="", author=""
        ), status

    @app.get("/search")
    def search():
        query = request.args.get("q", "").strip()
        author = request.args.get("author", "").strip()
        comments = get_db().execute("SELECT * FROM comments ORDER BY id DESC").fetchall()
        results = [comment for comment in comments if matches_search(comment, query, author)]
        return render_template("search.html", comments=results, query=query, author=author)

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000)
