"""Create private credentials once, only for a fresh, local course installation."""
from pathlib import Path
import secrets
import os

ROSTER = (
    ("PENG Ao", "peng_ao", "管理员"),
    ("LYU Xingzhi", "lyu_xingzhi", "成员"),
    ("XU Xiaodong", "xu_xiaodong", "成员"),
    ("WANG Sikai", "wang_sikai", "成员"),
    ("ZHAO Zhe", "zhao_zhe", "成员"),
)

def main():
    folder = Path(__file__).resolve().parent
    sheet = folder / "Story_Branch_Accounts.txt"
    if any(path.exists() for path in (sheet, folder/"data/projects.db", folder/"data/team-credentials.json")):
        raise SystemExit("Local setup exists. Nothing changed. See README.md before continuing.")
    lines = ["# Local use only. Do not submit or share. Name | Username | Password | Role"]
    for name, user, role in ROSTER:
        lines.append(f"{name} | {user} | {secrets.token_urlsafe(20)} | {role}")
    with open(sheet, "x", encoding="utf-8-sig", opener=lambda p, f: os.open(p,f,0o600)) as fp:
        fp.write("\n".join(lines) + "\n")
    print("Created Story_Branch_Accounts.txt locally. Run start_local.cmd and sign in using one row.")

if __name__ == "__main__":
    main()
