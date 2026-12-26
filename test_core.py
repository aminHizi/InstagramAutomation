import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from core import MAX_CAPTION, Post, preview, problems, read_posts

HERE = Path(__file__).parent


def post(caption="Hello #one", image=""):
    return Post(datetime(2027, 1, 4, 18), "Title", caption, image)


class Checks(unittest.TestCase):
    def test_good_post_has_no_problems(self):
        self.assertEqual(problems(post(), HERE), [])

    def test_finds_each_problem(self):
        self.assertIn("no caption", problems(post(""), HERE))
        self.assertIn("3 characters too long", problems(post("a" * (MAX_CAPTION + 3)), HERE)[0])
        self.assertIn("6 hashtags", problems(post("#a #b #c #d #e #f"), HERE)[0])
        self.assertIn("image not found", problems(post(image="nope.jpg"), HERE)[0])

    def test_posts_are_sorted_by_date(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "p.csv"
            f.write_text("when,title,caption,image\n2027-01-09 10:00,B,b,\n2027-01-04 10:00,A,a,\n", encoding="utf-8")
            self.assertEqual([p.title for p in read_posts(f)], ["A", "B"])

    def test_bad_date_names_the_line(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "p.csv"
            f.write_text("when,title,caption,image\ntomorrow,A,a,\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Line 2"):
                read_posts(f)

    def test_captions_cannot_add_html(self):
        self.assertNotIn("<script>", preview([post("<script>alert(1)</script>")], HERE))


if __name__ == "__main__":
    unittest.main()
