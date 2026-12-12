"""Local course walkthrough with public example accounts and isolated data."""
import argparse
from contextlib import closing
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import webbrowser

import uvicorn

from .auth import AuthStore, COOKIE
from .contracts import LABELS, STAGES
from .samples import SAMPLES, SELECTED_CONCEPT
from .workspace import WorkspaceStore


REVIEW_DB = Path(__file__).resolve().parent.parent / "data" / "review.db"
REVIEW_USERS = (("reviewer", "Demo Admin", "admin"), ("writer", "Demo Writer", "member"))
DEMO_PASSWORD = "StoryBranch-Demo"  # Public fixture for this isolated exercise only.


def seed(path):
    store = WorkspaceStore(path)
    auth = AuthStore(path)
    auth.provision(REVIEW_USERS, {u: DEMO_PASSWORD for u, _, _ in REVIEW_USERS})
    with auth.connect() as c:
        actor = dict(c.execute("SELECT id,name FROM users WHERE username='reviewer'").fetchone())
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


def prepare_review(path):
    """Publish a complete example once. Never add demo users to an existing DB."""
    if path.exists():
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as c:
            if not c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='local_review'").fetchone():
                raise ValueError("Not a review database. Keep the original file and use a fresh project folder.")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as folder:
        draft = Path(folder) / "review.db"
        seed(draft)
        with closing(sqlite3.connect(draft)) as c:
            c.execute("CREATE TABLE local_review (version INTEGER)")
        # Exclusive creation avoids overwriting another launch or a team database.
        with path.open("xb") as dest:
            dest.write(draft.read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8767)
    parser.add_argument("--open", action="store_true", help="Open the login page after startup.")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("Choose a port between 1 and 65535.")
    prepare_review(REVIEW_DB)
    # Import the application only after isolating the database and model settings.
    os.environ.update(STUDIO_DB_PATH=str(REVIEW_DB), STUDIO_ALLOWED_HOSTS="127.0.0.1,localhost",
                      STUDIO_COOKIE_SECURE="0", DEEPSEEK_API_KEY="", DEEPSEEK_MAX_TOKENS="81920")
    from .main import app
    app.state.public_demo_password = DEMO_PASSWORD
    app.state.session_cookie = COOKIE + "_review"
    url = f"http://127.0.0.1:{args.port}/login"

    class ReviewServer(uvicorn.Server):
        async def startup(self, sockets=None):
            await super().startup(sockets=sockets)
            if self.started:
                print(f"Local demo: {url}   |   reviewer or writer   |   {DEMO_PASSWORD}", flush=True)
                if args.open:
                    webbrowser.open(url)

    try:
        ReviewServer(uvicorn.Config(app, host="127.0.0.1", port=args.port)).run()
    except KeyboardInterrupt:
        # Uvicorn may re-raise the terminal interrupt after a graceful shutdown.
        print("Local demo stopped.")


if __name__ == "__main__":
    main()
