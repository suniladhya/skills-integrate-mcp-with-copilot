"""Interactively add a teacher account to src/teachers.json."""

import getpass
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.teacher_auth import (  # noqa: E402
    CREDENTIALS_FILE,
    create_teacher_record,
    load_teacher_credentials,
)


def main() -> None:
    username = input("Teacher username: ").strip()
    if not username:
        raise ValueError("Username cannot be empty")

    password = getpass.getpass("Teacher password: ")
    if not password:
        raise ValueError("Password cannot be empty")
    if password != getpass.getpass("Confirm password: "):
        raise ValueError("Passwords do not match")

    teachers = load_teacher_credentials()
    if any(teacher["username"] == username for teacher in teachers):
        raise ValueError(f"Teacher account already exists: {username}")

    teachers.append(create_teacher_record(username, password))
    temporary_path = CREDENTIALS_FILE.with_suffix(".json.tmp")
    with temporary_path.open("w", encoding="utf-8") as credentials_file:
        json.dump({"teachers": teachers}, credentials_file, indent=2)
        credentials_file.write("\n")
    os.replace(temporary_path, CREDENTIALS_FILE)
    print(f"Added teacher account '{username}' to {CREDENTIALS_FILE}")


if __name__ == "__main__":
    main()
