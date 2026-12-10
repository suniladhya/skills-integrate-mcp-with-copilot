"""Load and verify teacher credentials stored as salted password hashes."""

import hashlib
import hmac
import json
import os
import secrets
from pathlib import Path

CREDENTIALS_FILE = Path(
    os.environ.get(
        "TEACHER_CREDENTIALS_FILE",
        Path(__file__).with_name("teachers.json"),
    )
)
PASSWORD_HASH_ITERATIONS = 600_000


def hash_password(password: str) -> dict[str, str | int]:
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PASSWORD_HASH_ITERATIONS
    )
    return {
        "salt": salt.hex(),
        "password_hash": password_hash.hex(),
        "iterations": PASSWORD_HASH_ITERATIONS,
    }


def load_teacher_credentials(
    path: Path = CREDENTIALS_FILE,
) -> list[dict[str, str | int]]:
    try:
        with path.open(encoding="utf-8") as credentials_file:
            data = json.load(credentials_file)
    except FileNotFoundError as error:
        raise RuntimeError(f"Teacher credentials file not found: {path}") from error
    except json.JSONDecodeError as error:
        raise RuntimeError(f"Invalid JSON in teacher credentials file: {path}") from error

    teachers = data.get("teachers") if isinstance(data, dict) else None
    if not isinstance(teachers, list):
        raise RuntimeError("Teacher credentials must contain a 'teachers' list")

    validated_teachers = []
    seen_usernames = set()
    for teacher in teachers:
        if not isinstance(teacher, dict):
            raise RuntimeError("Each teacher credential must be a JSON object")

        username = teacher.get("username")
        salt = teacher.get("salt")
        password_hash = teacher.get("password_hash")
        iterations = teacher.get("iterations")
        if (
            not isinstance(username, str)
            or not username
            or username in seen_usernames
            or not isinstance(salt, str)
            or not isinstance(password_hash, str)
            or not isinstance(iterations, int)
            or isinstance(iterations, bool)
            or not 100_000 <= iterations <= 2_000_000
        ):
            raise RuntimeError("Invalid teacher credential entry")

        try:
            salt_bytes = bytes.fromhex(salt)
            password_hash_bytes = bytes.fromhex(password_hash)
        except ValueError as error:
            raise RuntimeError("Invalid teacher credential hash encoding") from error
        if len(salt_bytes) != 16 or len(password_hash_bytes) != 32:
            raise RuntimeError("Invalid teacher credential hash length")

        validated_teachers.append(
            {
                "username": username,
                "salt": salt,
                "password_hash": password_hash,
                "iterations": iterations,
            }
        )
        seen_usernames.add(username)

    return validated_teachers


def verify_teacher_credentials(
    username: str,
    password: str,
    path: Path = CREDENTIALS_FILE,
) -> bool:
    for teacher in load_teacher_credentials(path):
        if hmac.compare_digest(teacher["username"], username):
            candidate_hash = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                bytes.fromhex(teacher["salt"]),
                teacher["iterations"],
            )
            return hmac.compare_digest(
                candidate_hash.hex(), teacher["password_hash"]
            )
    return False


def create_teacher_record(username: str, password: str) -> dict[str, str | int]:
    return {"username": username, **hash_password(password)}
