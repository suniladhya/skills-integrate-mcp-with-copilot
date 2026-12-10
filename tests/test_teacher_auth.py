import json
import tempfile
import unittest
from pathlib import Path

from src.teacher_auth import (
    create_teacher_record,
    load_teacher_credentials,
    verify_teacher_credentials,
)


class TeacherAuthTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.credentials_path = Path(self.temp_dir.name) / "teachers.json"
        self.credentials_path.write_text(
            json.dumps(
                {"teachers": [create_teacher_record("teacher1", "correct-horse")]}
            ),
            encoding="utf-8",
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_verifies_teacher_credentials(self):
        self.assertTrue(
            verify_teacher_credentials(
                "teacher1", "correct-horse", self.credentials_path
            )
        )

    def test_rejects_unknown_teacher_and_incorrect_password(self):
        self.assertFalse(
            verify_teacher_credentials("student1", "correct-horse", self.credentials_path)
        )
        self.assertFalse(
            verify_teacher_credentials("teacher1", "wrong-password", self.credentials_path)
        )

    def test_rejects_malformed_credentials(self):
        self.credentials_path.write_text('{"teachers": "not-a-list"}', encoding="utf-8")
        with self.assertRaises(RuntimeError):
            load_teacher_credentials(self.credentials_path)


if __name__ == "__main__":
    unittest.main()
