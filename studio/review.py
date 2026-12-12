"""在本机运行小组创作工作台。"""
import argparse
from contextlib import closing
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import webbrowser

import uvicorn

from .auth import AuthStore
from .bootstrap import MEMBERS, read_passwords
from .contracts import LABELS, STAGES
from .samples import SAMPLES, SELECTED_CONCEPT
from .workspace import WorkspaceStore


LOCAL_DB = Path(__file__).resolve().parent.parent / "data" / "projects.db"


def seed(store):
    actor = {"name": "内置样例"}
    project = store.create({"title": "The Signature · 六阶段样例", "brief": SAMPLES["brief"]}, actor)
    pid = project["id"]
    branch = project["branches"][0]

    def record(stage, action, body, label):
        result = store.append(pid, branch["id"], branch["head"], label, "本地预置样例，未调用模型。",
                              body, "demo", "fixed-sample", {}, actor, stage, action)
        branch["head"] = next(b["head"] for b in result["branches"] if b["id"] == branch["id"])

    for stage in STAGES:
        if stage != "brief":
            record(stage, "edit", SAMPLES[stage], "样例稿 · " + LABELS[stage])
        if stage == "concept":
            record(stage, "select_concept", SELECTED_CONCEPT, "样例选择 · 方向一")
        record(stage, "confirm", SAMPLES[stage], "样例确认 · " + LABELS[stage])

    fork = store.fork(pid, {"version_id": branch["head"], "name": "先查条款 · 待检查"})
    branch = {"id": fork["branch_id"], "head": branch["head"]}
    changed = SAMPLES["character"].replace("压力下倾向直接对质", "压力下先逐条核对协议，再决定是否对质")
    record("character", "edit", changed, "改变 Maya 应对压力的方式")
    record("character", "confirm", changed, "样例确认 · 人物与关系")


def prepare_local(path):
    """Load the roster once and add the sample only on a fresh installation."""
    path = Path(path)
    if path.exists():
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as c:
            tables = {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if "users" not in tables or "local_review" in tables:
                raise ValueError("无法确认现有数据库的来源。请保留原文件，在新目录解压并启动。")
            roster = set(c.execute("SELECT username,name,role FROM users"))
            if roster == set(MEMBERS):
                return
            if roster or "w_projects" not in tables or c.execute("SELECT 1 FROM w_projects LIMIT 1").fetchone():
                raise ValueError("现有数据库的成员与小组名单不一致。请先备份，再按说明核对账号。")
        # An empty database can be left by a manual server start before setup.
        AuthStore(path).provision(MEMBERS, read_passwords(path))
        seed(WorkspaceStore(path))
        return

    passwords = read_passwords(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as folder:
        draft = Path(folder) / path.name
        store = WorkspaceStore(draft)
        AuthStore(draft).provision(MEMBERS, passwords)
        seed(store)
        # Exclusive creation preserves an existing database on concurrent launch.
        with path.open("xb") as dest:
            dest.write(draft.read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument("--open", action="store_true", help="启动后打开登录页。")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("端口应在 1 到 65535 之间。")
    try:
        prepare_local(LOCAL_DB)
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))
    # Local startup never sends content to a model without an explicit choice.
    os.environ.update(STUDIO_DB_PATH=str(LOCAL_DB), STUDIO_ALLOWED_HOSTS="127.0.0.1,localhost",
                      STUDIO_COOKIE_SECURE="0", DEEPSEEK_API_KEY="", DEEPSEEK_MAX_TOKENS="81920")
    from .main import app
    url = f"http://127.0.0.1:{args.port}/login"

    class LocalServer(uvicorn.Server):
        async def startup(self, sockets=None):
            await super().startup(sockets=sockets)
            if self.started:
                print(f"工作台已启动，请用小组成员账号登录 {url}", flush=True)
                if args.open:
                    webbrowser.open(url)

    try:
        LocalServer(uvicorn.Config(app, host="127.0.0.1", port=args.port)).run()
    except KeyboardInterrupt:
        print("工作台已停止。")


if __name__ == "__main__":
    main()
