"""读取单独提供的成员账号表，初始化或同步本机的五个账号。"""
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


SHEET_NAME = "Story_Branch_Accounts.txt"


def _unique_fields(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("账号表中存在重复账号。")
    return dict(pairs)


def read_passwords(path):
    """Use the private team configuration or the separately delivered account sheet."""
    config = path.with_name("team-credentials.json")
    sheet = path.parent.parent / SHEET_NAME
    try:
        if config.is_file():
            passwords = json.loads(config.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique_fields)
            if not isinstance(passwords, dict):
                raise ValueError("请检查小组账号配置，文件应包含账号与密码的对应关系。")
            return passwords
        expected = {username: (name, "管理员" if role == "admin" else "成员")
                    for username, name, role in MEMBERS}
        pairs = []
        for line in sheet.read_text(encoding="utf-8-sig").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            fields = [part.strip() for part in line.split("|")]
            if len(fields) != 4:
                raise ValueError("账号表格式有误，请使用小组提供的原文件。")
            name, username, password, role = fields
            if expected.get(username) != (name, role):
                raise ValueError("账号表中的姓名、账号或角色不匹配。")
            pairs.append((username, password))
        return _unique_fields(pairs)
    except FileNotFoundError:
        raise ValueError(f"首次启动需要小组单独提供的账号表。请将 {SHEET_NAME} "
                         "放到 start_local.cmd 所在文件夹，然后重新启动。") from None
    except (UnicodeError, json.JSONDecodeError):
        raise ValueError("无法读取账号配置，请使用原始 UTF-8 文件。") from None


def initialize(path, *, sync=False):
    path = Path(path)
    passwords = read_passwords(path)
    WorkspaceStore(path)
    return AuthStore(path).provision(MEMBERS, passwords, sync=sync)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sync", action="store_true", help="备份后同步现有账号。")
    args = parser.parse_args()
    path = Path(os.getenv("STUDIO_DB_PATH", str(Path(__file__).resolve().parent.parent / "data/projects.db")))
    try:
        created, updated = initialize(path, sync=args.sync)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(f"小组账号已就绪，新增 {created} 个，更新 {updated} 个。")


if __name__ == "__main__":
    main()
