import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import install as w


class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.agents = ["codex", "claude", "orca", "workbuddy", "codebuddy"]
        for agent in ("workbuddy", "codebuddy"):
            (self.home / w.LINKS[agent]).mkdir(parents=True)
        self.soul = self.home / w.RULES["orca"]
        self.soul.parent.mkdir(parents=True)
        self.soul.write_text("# 开发总控\n\n## 授权记录\n仅本地\n")
        self.soul.chmod(0o600)
        self.original = self.soul.read_bytes()
        self.changes = w.plan(self.home, self.agents)

    def install(self):
        w.apply(self.home, self.changes)
        return next((self.home / ".agent-workflow/backups").glob("*.json")).name

    def test_install_and_restore(self):
        name = self.install()
        self.assertFalse(w.plan(self.home, self.agents))
        self.assertEqual(self.soul.stat().st_mode & 0o777, 0o600)
        self.assertTrue(self.soul.read_text().endswith("## 授权记录\n仅本地\n"))
        for f in w.FILES:
            for root in w.LINKS.values():
                self.assertEqual((self.home / root / f).read_bytes(),
                                 (self.home / ".agents/skills" / f).read_bytes())
        w.apply(self.home, w.restore(self.home, name))
        self.assertEqual(self.soul.read_bytes(), self.original)
        self.assertFalse((self.home / w.STATE).exists())
        self.assertEqual(w.plan(self.home, self.agents), self.changes)

    def test_interruption_and_manual_change(self):
        name = self.install()
        self.soul.write_bytes(self.original)
        self.assertNotIn(w.RULES["orca"], w.restore(self.home, name))
        self.soul.write_text("不同的用户工作")
        with self.assertRaises(ValueError):
            w.restore(self.home, name)

    def test_fail_mid_write(self):
        write = w.write
        def fail(home, key, old, new):
            if key == w.RULES["orca"]:
                raise OSError("simulated")
            write(home, key, old, new)
        with patch.object(w, "write", fail), self.assertRaises(OSError):
            self.install()
        self.assertEqual(w.plan(self.home, self.agents), self.changes)

    def test_preserve_manual_edits(self):
        self.install()
        p = self.home / w.RULES["codex"]
        p.write_text(p.read_text() + "额外规则\n")
        self.assertFalse(w.plan(self.home, self.agents))
        p.write_text(p.read_text().replace(w.START, "变化"))
        with self.assertRaises(ValueError):
            w.plan(self.home, self.agents)

    def test_unknown_or_link(self):
        p = self.home / w.RULES["claude"]
        p.parent.mkdir()
        p.write_text("自定义限制\n")
        with self.assertRaises(ValueError):
            w.plan(self.home, self.agents)
        p.unlink()
        p.symlink_to(self.soul)
        with self.assertRaises(ValueError):
            w.plan(self.home, self.agents)
