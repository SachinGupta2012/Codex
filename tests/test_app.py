import os
import tempfile
import unittest
from pathlib import Path

import app


class MessageBoardTests(unittest.TestCase):
    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(delete=False)
        self.temp_db.close()
        app.DATABASE = Path(self.temp_db.name)
        app.init_db()

    def tearDown(self):
        os.unlink(self.temp_db.name)

    def test_can_add_and_get_message(self):
        app.add_message("Ada", "Hello database")
        messages = app.get_messages()
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0][0], "Ada")
        self.assertEqual(messages[0][1], "Hello database")

    def test_index_contains_saved_message(self):
        app.add_message("Linus", "Nice site")
        page = app.render_index()
        self.assertIn("Linus", page)
        self.assertIn("Nice site", page)


if __name__ == "__main__":
    unittest.main()
