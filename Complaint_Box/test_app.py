import pathlib
import tempfile
import unittest
from unittest.mock import patch
from app import app, get_all_complaints

FORM = {"name": "Synthetic User", "email": "demo@example.invalid", "complaint": "Synthetic complaint"}

class ComplaintTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.previous = app.config["DATABASE"]
        app.config["DATABASE"] = str(pathlib.Path(self.temp.name) / "test.db")
        self.client = app.test_client()

    def tearDown(self):
        app.config["DATABASE"] = self.previous
        self.temp.cleanup()

    def test_home_initializes_database_and_static_script(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/static/js/script.js").status_code, 200)
        self.assertEqual(get_all_complaints(), [])

    def test_mocked_ollama_success_persists_one_record(self):
        with patch("app.ollama.chat", return_value={"message": {"content": "Synthetic AI reply"}}):
            response = self.client.post("/", data=FORM)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Synthetic AI reply", response.data)
        self.assertEqual(len(get_all_complaints()), 1)

    def test_invalid_input_and_unavailable_ai_do_not_persist_records(self):
        self.assertEqual(self.client.post("/", data={}).status_code, 400)
        with patch("app.ollama.chat", side_effect=RuntimeError("mock internal detail")):
            response = self.client.post("/", data=FORM)
        self.assertEqual(response.status_code, 503)
        self.assertNotIn(b"mock internal detail", response.data)
        self.assertEqual(get_all_complaints(), [])

if __name__ == "__main__":
    unittest.main()
