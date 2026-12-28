"""Create the first Admin account.

Usage:
    python -m backend.app.scripts.seed_admin --email admin@uni.edu --password "StrongPass123"
"""

import argparse
import getpass
import sys

from sqlalchemy import func

from backend.app.core.database import SessionLocal
from backend.app.core.password import hash_password
from backend.app.models.user_account import UserAccount


def parse_args():
    parser = argparse.ArgumentParser(description="Create or reset a university timetable Admin account.")
    parser.add_argument("--email", required=True, help="Admin login email")
    parser.add_argument("--password", help="Admin password (min 8 characters). Prompted if omitted.")
    parser.add_argument("--update", action="store_true", help="Reset password if the account already exists")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    email = args.email.strip()
    password = args.password

    if not password:
        password = getpass.getpass("Admin password: ")

    if len(password) < 8:
        print("Password must be at least 8 characters.", file=sys.stderr)
        return 1

    db = SessionLocal()

    try:
        existing = (
            db.query(UserAccount)
            .filter(func.lower(UserAccount.email) == email.lower())
            .first()
        )

        if existing is not None:
            if not args.update:
                print("An account with this email already exists. Use --update to reset its password.")
                return 1

            if existing.role != "Admin":
                print("This email belongs to a non-Admin account. Use another email.", file=sys.stderr)
                return 1

            existing.password_hash = hash_password(password)
            existing.is_active = True
            db.commit()
            print(f"Admin password updated for {existing.email}")
            return 0

        account = UserAccount(
            email=email,
            password_hash=hash_password(password),
            role="Admin",
            teacher_id=None,
            student_id=None,
            is_active=True,
        )

        db.add(account)
        db.commit()
        print(f"Admin account created: {email}")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
