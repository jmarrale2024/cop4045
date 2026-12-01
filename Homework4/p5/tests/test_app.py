import tempfile
import unittest
from pathlib import Path

from app import create_app, get_db


class CommentBoardTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.config = {
            "TESTING": True,
            "SECRET_KEY": "test-key",
            "DATABASE": str(Path(self.temp_dir.name) / "comments.sqlite3"),
            "PROGRAM_AUTHOR": "Jacob",
        }
        self.app = create_app(self.config)
        self.client = self.app.test_client()

    def post_comment(self, author="Sam", comment="Watched the game last night.", hashtags="#NBA, #Heat"):
        self.client.get("/")
        with self.client.session_transaction() as session:
            token = session["csrf_token"]
        return self.client.post("/", data={
            "author": author, "comment": comment, "hashtags": hashtags, "csrf_token": token
        })

    def test_empty_pages_and_author_credit(self):
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn(b"Every conversation starts somewhere", home.data)
        self.assertIn(b"Program author: <strong>Jacob</strong>", home.data)
        self.assertEqual(self.client.get("/search").status_code, 200)
        with self.client.get("/static/style.css") as response:
            self.assertEqual(response.status_code, 200)

    def test_comment_session_timestamp_and_persistence(self):
        response = self.post_comment()
        self.assertEqual(response.status_code, 303)
        with self.client.session_transaction() as session:
            self.assertEqual(session["username"], "Sam")
        home = self.client.get("/").get_data(as_text=True)
        self.assertIn("Hello, Sam", home)
        self.assertIn('value="Sam"', home)
        self.assertIn("<table", home)
        self.assertIn("UTC</time>", home)
        # A fresh application and browser still see the stored comment.
        second_app = create_app(self.config)
        self.assertIn(b"Watched the game", second_app.test_client().get("/").data)
        with self.app.app_context():
            row = get_db().execute("SELECT * FROM comments").fetchone()
            self.assertEqual(row["hashtags"], "#NBA #Heat")
            self.assertTrue(row["created_at"].endswith("+00:00"))
            self.assertEqual(get_db().execute("SELECT COUNT(*) FROM comments").fetchone()[0], 1)

    def test_name_changes_and_sessions_are_independent(self):
        self.post_comment(author="Sam")
        self.post_comment(author="Alice")
        self.assertIn(b"Hello, Alice", self.client.get("/").data)
        other_client = self.app.test_client()
        with other_client.session_transaction() as session:
            self.assertNotIn("username", session)

    def test_validation_preserves_input_without_saving(self):
        for fields in (
            {"author": " "}, {"author": "A" * 81}, {"comment": " "},
            {"comment": "X" * 4001}, {"hashtags": "#not-valid"},
            {"hashtags": " ".join(f"#tag{i}" for i in range(11))},
        ):
            with self.subTest(fields=next(iter(fields))):
                self.assertEqual(self.post_comment(**fields).status_code, 400)
        response = self.post_comment(comment="Keep this draft", hashtags="#bad-tag")
        self.assertIn(b"Keep this draft</textarea>", response.data)
        with self.app.app_context():
            self.assertEqual(get_db().execute("SELECT COUNT(*) FROM comments").fetchone()[0], 0)

    def test_forged_form_does_not_save(self):
        response = self.client.post("/", data={"author": "Sam", "comment": "Forged post"})
        self.assertEqual(response.status_code, 400)
        response = self.client.post("/", data={
            "author": "Sam", "comment": "Forged post", "csrf_token": "invalid-☃"
        })
        self.assertEqual(response.status_code, 400)
        self.assertNotIn(b"Forged post", self.client.get("/").data)

    def test_hashtag_normalization_inline_tags_and_links(self):
        self.post_comment(comment="Discuss #Heat and #Sports", hashtags="NBA, #nba Heat")
        with self.app.app_context():
            self.assertEqual(get_db().execute("SELECT hashtags FROM comments").fetchone()[0], "#NBA #Heat #Sports")
        self.assertIn(b'href="/search?q=%23NBA"', self.client.get("/").data)

    def test_search_words_tags_authors_and_combined_filters(self):
        self.post_comment(author="Sam", comment="Watched the GAME last night.", hashtags="#NBA #Heat")
        self.post_comment(author="Alice", comment="Any game on today?", hashtags="#NBA")
        self.post_comment(author="Sam", comment="Practice game tomorrow.", hashtags="#NBA2")
        response = self.client.get("/search", query_string={"q": "game, #nba", "author": "sAM"})
        self.assertIn(b"Watched the GAME", response.data)
        self.assertNotIn(b"Any game on today", response.data)
        self.assertNotIn(b"Practice game tomorrow", response.data)
        self.assertIn(b'value="game, #nba"', response.data)
        self.assertIn(b'value="sAM"', response.data)
        author_only = self.client.get("/search", query_string={"author": "lic"})
        self.assertIn(b"Any game on today", author_only.data)
        self.assertNotIn(b"Watched the GAME", author_only.data)
        no_results = self.client.get("/search?q=unmatched")
        self.assertIn(b"No comments found", no_results.data)
        all_results = self.client.get("/search")
        self.assertIn(b"3 results", all_results.data)
        self.assertLess(all_results.data.index(b"Practice game tomorrow"), all_results.data.index(b"Watched the GAME"))

    def test_html_is_escaped_and_sql_like_text_is_literal(self):
        author = "O'Brien"
        body = '<script>alert("hello")</script> 100%_complete'
        self.assertEqual(self.post_comment(author=author, comment=body, hashtags="").status_code, 303)
        home = self.client.get("/")
        self.assertNotIn(b"<script>", home.data)
        self.assertIn(b"&lt;script&gt;", home.data)
        self.assertIn(b"1 result", self.client.get("/search?q=100%25_complete").data)
        self.assertIn(b"0 results", self.client.get("/search", query_string={"author": "' OR 1=1 --"}).data)


if __name__ == "__main__":
    unittest.main()
