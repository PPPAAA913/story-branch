"""Install the five private accounts from a file beside the local database."""
import argparse
import json
import os
from pathlib import Path

from .auth import AuthStore
from .workspace import WorkspaceStore

MEMBERS = [
    ("peng_ao", "PENG Ao", "admin"),
    ("lyu_xingzhi", "LYU Xingzhi", "member"),
    ("xu_xiaodong", "XU Xiaodong", "member"),
    ("wang_sikai", "WANG Sikai", "member"),
    ("zhao_zhe", "ZHAO Zhe", "member"),
]


def _unique_fields(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("The credentials file has duplicate fields.")
    return dict(pairs)


def initialize(path, *, sync=False):
    path = Path(path)
    credentials = path.with_name("team-credentials.json")
    try:
        passwords = json.loads(credentials.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique_fields)
    except FileNotFoundError:
        raise ValueError("Missing team-credentials.json beside the database. "
                         "For the local course demo run: python -m studio.review") from None
    except (UnicodeError, json.JSONDecodeError):
        raise ValueError("Invalid credentials file. Use a UTF-8 JSON object.") from None
    if not isinstance(passwords, dict):
        raise ValueError("Expected a JSON object mapping usernames to passwords.")
    WorkspaceStore(path)
    return AuthStore(path).provision(MEMBERS, passwords, sync=sync)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sync", action="store_true", help="Update existing accounts in place after backup.")
    args = parser.parse_args()
    path = Path(os.getenv("STUDIO_DB_PATH", str(Path(__file__).resolve().parent.parent / "data/projects.db")))
    try:
        created, updated = initialize(path, sync=args.sync)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(f"Team accounts ready. Created: {created}. Updated: {updated}.")


if __name__ == "__main__":
    main()
