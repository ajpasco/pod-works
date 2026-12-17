import tempfile
import unittest

from shelf import create_app


class AppTests(unittest.TestCase):
    def test_every_page_has_the_top_bar(self):
        with tempfile.TemporaryDirectory() as data:
            page = create_app(data).test_client().get("/").get_data(as_text=True)
        self.assertIn('<span class="brand">Shelf</span>', page)
        self.assertIn("Every book I have read, and the one I am reading now", page)
