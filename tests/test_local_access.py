import json
from pathlib import Path
import tempfile
import unittest

from studio.auth import AuthStore
from studio.bootstrap import MEMBERS, SHEET_NAME, initialize
from studio.review import prepare_local
from studio.workspace import WorkspaceStore


class LocalAccessTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.sheet = Path(tmp.name) / SHEET_NAME
        self.db = Path(tmp.name) / "data" / "projects.db"
        self.db.parent.mkdir()
        self.file = self.db.with_name("team-credentials.json")
        self.values = {user: "test-only-" + user for user, _, _ in MEMBERS}

    def configure(self, values):
        self.file.write_text(json.dumps(values), encoding="utf-8")

    def test_fixed_credentials_survive_repeated_setup_without_resetting_sessions(self):
        self.configure(self.values)
        self.assertEqual(initialize(self.db), (5, 0))
        auth = AuthStore(self.db)
        sessions = {}
        for username, name, role in MEMBERS:
            token, error = auth.login(username, self.values[username], "local")
            self.assertIsNone(error)
            sessions[token] = auth.user(token)
            self.assertEqual((name, role), (sessions[token]["name"], sessions[token]["role"]))
        self.assertEqual(1, sum(user["role"] == "admin" for user in sessions.values()))
        self.assertEqual(initialize(self.db, sync=True), (0, 0))
        for token, expected in sessions.items():
            self.assertEqual(auth.user(token), expected)
        self.assertFalse(list(self.db.parent.glob("initial-credentials*")))

    def test_sync_revokes_only_changed_sessions_and_preserves_membership_and_history(self):
        self.configure(self.values)
        initialize(self.db)
        auth = AuthStore(self.db)
        store = WorkspaceStore(self.db)
        token, _ = auth.login("peng_ao", self.values["peng_ao"], "local")
        other, _ = auth.login("zhao_zhe", self.values["zhao_zhe"], "local")
        actor = auth.user(token)
        project = store.create({"title": "Test", "brief": "Keep this"}, actor)
        self.configure(dict(self.values, peng_ao="changed-local-test"))
        with self.assertRaises(ValueError):
            initialize(self.db)
        self.assertEqual(auth.user(token), actor)
        self.assertEqual(initialize(self.db, sync=True), (0, 1))
        self.assertIsNone(auth.user(token))
        self.assertIsNotNone(auth.user(other))
        self.assertEqual(auth.login("peng_ao", self.values["peng_ao"], "local")[1], "invalid")
        new, _ = auth.login("peng_ao", "changed-local-test", "local")
        self.assertEqual(auth.user(new), actor)
        self.assertTrue(auth.member(project["id"], actor["id"]))
        self.assertEqual(store.project(project["id"]), project)

    def test_incomplete_or_invalid_configuration_does_not_partially_change_accounts(self):
        with self.assertRaises(ValueError):
            initialize(self.db)
        self.configure(self.values)
        initialize(self.db)
        for invalid in [{}, dict(self.values, extra="invalid-extra"),
                        dict(self.values, peng_ao="should-not-change", zhao_zhe="short")]:
            self.configure(invalid)
            with self.assertRaises(ValueError):
                initialize(self.db, sync=True)
        self.file.write_text('{"peng_ao": "invalid", "peng_ao": "duplicate"}', encoding="utf-8")
        with self.assertRaises(ValueError):
            initialize(self.db, sync=True)
        self.assertIsNone(AuthStore(self.db).login("peng_ao", self.values["peng_ao"], "local")[1])

    def make_sheet(self):
        rows = ["# 小组成员", ""]
        for username, name, role in MEMBERS:
            label = "管理员" if role == "admin" else "成员"
            rows.append(f"{name:12} | {username:13} | {self.values[username]} | {label}")
        self.sheet.write_text("\n".join(rows), encoding="utf-8-sig")
        return rows

    def test_existing_team_projects_are_not_reseeded_or_reset(self):
        self.configure(self.values)
        initialize(self.db)
        auth = AuthStore(self.db)
        token, _ = auth.login("peng_ao", self.values["peng_ao"], "local")
        store = WorkspaceStore(self.db)
        saved = store.create({"title": "Work", "brief": "Existing story"}, auth.user(token))
        self.configure(dict(self.values, peng_ao="unintended-change"))
        prepare_local(self.db)
        self.assertEqual(len(store.projects()), 1)
        self.assertEqual(store.project(saved["id"]), saved)
        self.assertIsNotNone(auth.user(token))

    def test_missing_or_invalid_sheet_leaves_no_database(self):
        with self.assertRaisesRegex(ValueError, SHEET_NAME):
            prepare_local(self.db)
        rows = self.make_sheet()
        for bad in [rows[:-1], rows + rows[-1:], ["incorrect format"],
                    [r.replace("管理员", "成员") for r in rows],
                    [r.replace(self.values["peng_ao"], "short") for r in rows]]:
            self.sheet.write_text("\n".join(bad), encoding="utf-8")
            with self.assertRaises(ValueError) as caught:
                prepare_local(self.db)
            self.assertNotIn(self.values["peng_ao"], str(caught.exception))
            self.assertFalse(self.db.exists())

    def test_other_rosters_are_left_untouched(self):
        WorkspaceStore(self.db)
        auth = AuthStore(self.db)
        auth.provision([("different", "Other", "member")], {"different": "local-only-test"})
        self.make_sheet()
        with self.assertRaises(ValueError):
            prepare_local(self.db)
        with auth.connect() as c:
            self.assertEqual([r[0] for r in c.execute("SELECT username FROM users")], ["different"])

    def test_empty_existing_database_can_start(self):
        WorkspaceStore(self.db)
        AuthStore(self.db)
        self.make_sheet()
        prepare_local(self.db)
        self.assertEqual(len(WorkspaceStore(self.db).projects()), 1)

    def test_sheet_provisions_only_the_team_and_preserves_changes_after_removal(self):
        self.make_sheet()
        prepare_local(self.db)
        self.sheet.unlink()
        store = WorkspaceStore(self.db)
        auth = AuthStore(self.db)
        with auth.connect() as c:
            self.assertEqual(set(map(tuple, c.execute("SELECT username,name,role FROM users"))), set(MEMBERS))
        for username, name, role in MEMBERS:
            token, error = auth.login(username, self.values[username], "local")
            self.assertIsNone(error)
            user = auth.user(token)
            self.assertEqual((user["name"], user["role"]), (name, role))
            self.assertEqual(len(store.projects(user["id"])), 1)
        sample = store.project(store.projects()[0]["id"])
        versions = {v["id"]: v["stage_status"] for v in sample["versions"]}
        main, alternate = sample["branches"]
        self.assertEqual(list(versions[main["head"]].values()), ["confirmed"] * 6)
        self.assertEqual({s for s, state in versions[alternate["head"]].items() if state == "stale"},
                         {"outline", "scenes", "script"})
        saved = store.create({"title": "My notes", "brief": "A new story"}, user)
        prepare_local(self.db)
        self.assertEqual(len(store.projects()), 2)
        self.assertEqual(store.project(saved["id"]), saved)
        self.assertIsNotNone(auth.user(token))
