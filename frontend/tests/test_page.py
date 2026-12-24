"""The bundled files are exactly the published ones, and every text the page needs exists."""
import hashlib
import json
import re
import unittest
from pathlib import Path

FRONTEND = Path(__file__).resolve().parents[1]
WEB = FRONTEND / "web"
VENDOR = WEB / "vendor"


class Page(unittest.TestCase):
    def test_lock_file(self):
        listed = {"AGENTS.md", "vendor.lock.json"}
        for package in json.loads((VENDOR / "vendor.lock.json").read_text())["packages"].values():
            for name, entry in package["files"].items():
                self.assertEqual(hashlib.sha256((VENDOR / name).read_bytes()).hexdigest(), entry["sha256"], name)
                listed.add(name)
        self.assertEqual({p.name for p in VENDOR.iterdir()}, listed)

    def test_nothing_is_loaded_from_elsewhere(self):
        for name in ("index.html", "style.css"):
            self.assertNotRegex((WEB / name).read_text(), r"""(src|href)=["']https?:|url\(["']?https?:|@import""")

    def test_texts(self):
        keys = set(re.findall(r'^  "([^"]+)":', (WEB / "strings.js").read_text(), re.MULTILINE))
        code = "".join(p.read_text() for p in (FRONTEND / "server").glob("*.py"))
        used = {f"error.{c}" for c in re.findall(r'(?:Refused\(|alone=|"error": )"(\w+)"', code)} - {"error.option_"}
        used |= {"error.option_agent", "error.option_model"}
        for page in WEB.glob("*.js"):
            if page.name != "strings.js":
                used |= set(re.findall(r'\bt\("([^"]+)"', page.read_text()))
        self.assertEqual(used - keys, set())
        self.assertIn("error.gates_open", used)
