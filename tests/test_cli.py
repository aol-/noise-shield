"""Tests for Noise Shield CLI, web server, and standalone HTML/JS integrity."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import re
import subprocess
import threading
import time
import unittest
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI_PATH = ROOT / "noise-shield"
HTML_PATH = ROOT / "index.html"


def load_cli_module():
    loader = importlib.machinery.SourceFileLoader("noise_shield_cli", str(CLI_PATH))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


class TestNoiseShield(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cli = load_cli_module()

    def test_presets_build_valid_ffplay_commands(self) -> None:
        for key in self.cli.PRESETS:
            cmd = self.cli.build_ffplay_command(key, 0.25, duration=10)
            self.assertEqual(cmd[0], "ffplay")
            self.assertIn("-f", cmd)
            self.assertIn("lavfi", cmd)
            filtergraph = cmd[-1]
            self.assertIn("amerge=inputs=2", filtergraph)
            self.assertIn("alimiter=", filtergraph)
            self.assertIn("duration=10", filtergraph)

    def test_unknown_preset_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.cli.build_ffplay_command("nonexistent", 0.2)

    def test_find_web_root_locates_index_html(self) -> None:
        web_root = self.cli.find_web_root()
        self.assertTrue((web_root / "index.html").is_file())

    def test_html_contains_core_controls_and_health_briefing(self) -> None:
        html = HTML_PATH.read_text(encoding="utf-8")
        for needle in [
            "NOISE SHIELD",
            "ENGAGE SHIELD",
            "Leaf Blower Shield",
            "buildSeamlessStereoBuffer",
            "buildRainDropletsBuffer",
            "autoSculptEqFromRoom",
            "navigator.mediaSession",
            "HEALTH &amp; VENTILATION BRIEFING",
            "Gas Stove Emissions",
            "2-Stroke Exhaust",
        ]:
            self.assertIn(needle, html)

    def test_inline_script_parses_cleanly_with_deno_or_node(self) -> None:
        html = HTML_PATH.read_text(encoding="utf-8")
        scripts = re.findall(r"<script>([\s\S]*?)</script>", html)
        self.assertEqual(len(scripts), 1)
        js = scripts[0]
        # Verify balanced syntax via deno eval --check or Function parse
        res = subprocess.run(
            ["deno", "eval", "new Function(Deno.args[0]); console.log('JS_OK');", js],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, msg=f"JS syntax error: {res.stderr}")
        self.assertIn("JS_OK", res.stdout)

    def test_local_http_server_serves_index(self) -> None:
        handler = self.cli.functools.partial(self.cli._QuietHandler, directory=str(ROOT))
        with self.cli._ReusableTCPServer(("127.0.0.1", 0), handler) as httpd:
            port = httpd.server_address[1]
            t = threading.Thread(target=httpd.serve_forever, daemon=True)
            t.start()
            try:
                time.sleep(0.05)
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=3) as resp:
                    self.assertEqual(resp.status, 200)
                    body = resp.read().decode("utf-8")
                    self.assertIn("NOISE SHIELD", body)
            finally:
                httpd.shutdown()
                t.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
