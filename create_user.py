"""Create an admin or reviewer account. Run: python create_user.py"""
import sqlite3
from getpass import getpass

from database.db import add_user
from database.migrate import migrate
from services.auth import hash_password


def main():
    migrate()
    username = input("Username: ").strip()
    role = input("Role (admin/reviewer): ").strip().lower()
    password = getpass("Password (hidden while typing): ")
    repeat = getpass("Repeat password: ")

    if not username or role not in ("admin", "reviewer"):
        raise SystemExit("Enter a username and the role admin or reviewer.")
    if len(password) < 8 or password != repeat:
        raise SystemExit("Passwords must match and have at least 8 characters.")

    try:
        add_user(username, hash_password(password), role)
    except sqlite3.IntegrityError:
        raise SystemExit("That username already exists.")

    print(f"Created {role} account for {username}.")


if __name__ == "__main__":
    main()
