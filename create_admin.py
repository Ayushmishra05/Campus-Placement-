"""Create a login.  python create_admin.py --username admin --role admin   (password is prompted)"""
import argparse
import getpass

from auth.auth import create_user
from config import Config
from db.database import Database


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--username", required=True)
    ap.add_argument("--role", choices=["admin", "viewer"], default="admin")
    ap.add_argument("--password", help="omit to be prompted (recommended)")
    a = ap.parse_args()
    cfg = Config(); cfg.ensure_dirs()
    db = Database(cfg.database_url); db.init_schema(cfg.schema_path)
    pw = a.password or getpass.getpass("Password (min 6 chars): ")
    create_user(db, a.username, pw, a.role)
    print(f"Created {a.role} user '{a.username}'.")


if __name__ == "__main__":
    main()
