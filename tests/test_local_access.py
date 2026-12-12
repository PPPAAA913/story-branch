import json
from pathlib import Path
import tempfile
import unittest

from studio.auth import AuthStore
from studio.bootstrap import MEMBERS, initialize
from studio.review import DEMO_PASSWORD, prepare_review
from studio.workspace import WorkspaceStore


class LocalAccessTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / "projects.db"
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

    def test_demo_cannot_add_public_logins_to_team_data(self):
        self.configure(self.values)
        initialize(self.db)
        with self.assertRaises(ValueError):
            prepare_review(self.db)
        self.assertEqual(AuthStore(self.db).login("reviewer", DEMO_PASSWORD, "local")[1], "invalid")

    def test_demo_is_reusable_and_shows_branch_impact(self):
        demo = self.db.with_name("review.db")
        prepare_review(demo)
        store = WorkspaceStore(demo)
        auth = AuthStore(demo)
        for name, role in (("reviewer", "admin"), ("writer", "member")):
            token, _ = auth.login(name, DEMO_PASSWORD, "local")
            user = auth.user(token)
            self.assertEqual(user["role"], role)
            self.assertEqual(len(store.projects(user["id"])), 1)
        sample = store.project(store.projects()[0]["id"])
        versions = {v["id"]: v["stage_status"] for v in sample["versions"]}
        main, alternate = sample["branches"]
        self.assertEqual(list(versions[main["head"]].values()), ["confirmed"] * 6)
        self.assertEqual({s for s, state in versions[alternate["head"]].items() if state == "stale"},
                         {"outline", "scenes", "script"})
        saved = store.create({"title": "My notes", "brief": "A new story"}, user)
        prepare_review(demo)
        self.assertEqual(len(store.projects()), 2)
        self.assertEqual(store.project(saved["id"]), saved)
        self.assertFalse(self.db.exists())
