"""Tests for Noise Shield v1.1.0 CLI, safety guard, JSON export/import, web server, and HTML/JS integrity."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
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

    def test_presets_build_valid_ffplay_commands_with_safety_guard(self) -> None:
        for key in self.cli.PRESETS:
            cmd = self.cli.build_ffplay_command(key, 0.25, duration=10)
            self.assertEqual(cmd[0], "ffplay")
            self.assertIn("-f", cmd)
            self.assertIn("lavfi", cmd)
            filtergraph = cmd[-1]
            self.assertIn("amerge=inputs=2", filtergraph)
            self.assertIn("acompressor=", filtergraph)
            self.assertIn("alimiter=level=false:", filtergraph)
            self.assertIn("duration=10", filtergraph)

    def test_safety_limiter_guard_clamps_and_respects_no_rms_guard(self) -> None:
        # Extreme values must clamp cleanly without blowing up
        chain = self.cli.build_safety_filter_chain(limit_db=10.0, rms_ceiling_db=5.0, rms_guard=True)
        self.assertIn("acompressor=", chain)
        self.assertIn("alimiter=level=false:limit=", chain)

        peak_only = self.cli.build_safety_filter_chain(limit_db=-6.0, rms_ceiling_db=-16.0, rms_guard=False)
        self.assertNotIn("acompressor=", peak_only)
        self.assertIn("alimiter=level=false:limit=0.5012", peak_only)

    def test_nan_inf_cli_flags_rejected_and_coupled_rms_ceiling_parity(self) -> None:
        # Non-finite --vol, --limit-db, --rms-ceiling, --eq must be rejected cleanly (never silently maxing out!)
        for extra in (
            ["play", "--dry-run", "--json", "--vol", "nan"],
            ["play", "--dry-run", "--json", "--vol", "inf"],
            ["play", "--dry-run", "--json", "--limit-db", "nan"],
            ["play", "--dry-run", "--json", "--rms-ceiling", "-inf"],
            ["export", "--eq", "1,2,nan,4,5,6,7,8"],
        ):
            res = subprocess.run([sys.executable, str(CLI_PATH), *extra], capture_output=True, text=True)
            self.assertNotEqual(res.returncode, 0, msg=f"Expected non-zero exit for {extra}, got stdout={res.stdout}")

        # Coupled RMS ceiling: --limit-db -12 --rms-ceiling -6 must clamp BOTH JSON report & filtergraph to -13.5 dB
        res_coupled = subprocess.run(
            [sys.executable, str(CLI_PATH), "play", "--dry-run", "--json", "--limit-db", "-12", "--rms-ceiling", "-6"],
            capture_output=True, text=True, check=True,
        )
        obj = json.loads(res_coupled.stdout)
        self.assertEqual(obj["safety"]["peak_ceiling_db"], -12.0)
        self.assertEqual(obj["safety"]["rms_ceiling_db"], -13.5)
        self.assertIn("acompressor=threshold=0.2113:", obj["command"][-1])

    def test_unknown_preset_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.cli.build_ffplay_command("nonexistent", 0.2)

    def test_json_export_import_validate_and_play_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory(prefix="noise_shield_test_") as td:
            tmp = Path(td)
            exported = tmp / "custom.json"
            env = dict(os.environ, XDG_CONFIG_HOME=str(tmp / "xdg"))

            # Export custom EQ JSON via CLI
            res_exp = subprocess.run(
                [
                    sys.executable, str(CLI_PATH), "export",
                    "--preset", "blower",
                    "--name", "Window Leaf Guard",
                    "--eq", "3,6,7,5,1,-2,-4,-8",
                    "--limit-db", "-6.0",
                    "--rms-ceiling", "-16.0",
                    "--out", str(exported),
                ],
                capture_output=True, text=True, env=env, check=True,
            )
            self.assertIn("Exported preset", res_exp.stdout)
            data = json.loads(exported.read_text(encoding="utf-8"))
            self.assertEqual(data["schema"], "noise-shield-preset/v1")
            self.assertEqual(data["eq_db"], [3, 6, 7, 5, 1, -2, -4, -8])
            self.assertEqual(data["safety"]["peak_ceiling_db"], -6.0)

            # Validate-only import
            res_val = subprocess.run(
                [sys.executable, str(CLI_PATH), "import", str(exported), "--validate-only", "--json"],
                capture_output=True, text=True, env=env, check=True,
            )
            val_obj = json.loads(res_val.stdout)
            self.assertTrue(val_obj["valid"])
            self.assertIsNone(val_obj["saved_to"])

            # Save imported preset under isolated XDG_CONFIG_HOME
            res_imp = subprocess.run(
                [sys.executable, str(CLI_PATH), "import", str(exported), "--save-name", "my_window", "--json"],
                capture_output=True, text=True, env=env, check=True,
            )
            imp_obj = json.loads(res_imp.stdout)
            self.assertTrue(imp_obj["valid"])
            self.assertTrue(Path(imp_obj["saved_to"]).is_file())

            # Presets --json should now list the imported profile
            res_pre = subprocess.run(
                [sys.executable, str(CLI_PATH), "presets", "--json"],
                capture_output=True, text=True, env=env, check=True,
            )
            pre_obj = json.loads(res_pre.stdout)
            self.assertIn("my_window", pre_obj["imported"])

            # Play --preset-file --dry-run --json should resolve exact safety & EQ
            res_play = subprocess.run(
                [sys.executable, str(CLI_PATH), "play", "--preset-file", str(exported), "--dry-run", "--json"],
                capture_output=True, text=True, env=env, check=True,
            )
            play_obj = json.loads(res_play.stdout)
            self.assertTrue(play_obj["dry_run"])
            self.assertEqual(play_obj["safety"]["peak_ceiling_db"], -6.0)
            self.assertIn("equalizer=f=250:t=q:w=1.1:g=7", play_obj["command"][-1])

    def test_import_rejects_malformed_and_compact_web_format_accepted(self) -> None:
        # Compact web format {p, m, w, s, l, e} should normalize cleanly
        compact = {"p": "custom", "m": 60, "w": 80, "s": 10, "l": [10, 80, 40, 0, 0, 20, 0], "e": [1, 2, 3, 2, 0, -1, -2, -3]}
        norm = self.cli.validate_and_normalize_preset(compact)
        self.assertEqual(norm["schema"], "noise-shield-preset/v1")
        self.assertEqual(norm["eq_db"], [1.0, 2.0, 3.0, 2.0, 0.0, -1.0, -2.0, -3.0])

        # Compact format must reject booleans and non-finite layer values
        with self.assertRaises(ValueError):
            self.cli.validate_and_normalize_preset({"p": "x", "l": [True, 0, 0, 0, 0, 0, 0], "e": [0] * 8})
        with self.assertRaises(ValueError):
            self.cli.validate_and_normalize_preset({"p": "x", "l": [float("nan"), 0, 0, 0, 0, 0, 0], "e": [0] * 8})

        # Wrong band count must raise
        with self.assertRaises(ValueError):
            self.cli.validate_and_normalize_preset({"schema": "noise-shield-preset/v1", "eq_db": [1, 2, 3]})

        # Unsupported schema must raise
        with self.assertRaises(ValueError):
            self.cli.validate_and_normalize_preset({"schema": "other/v9", "eq_db": [0] * 8})

        # Non-finite / NaN / bad CLI file must exit non-zero
        with tempfile.TemporaryDirectory(prefix="noise_shield_bad_") as td:
            bad = Path(td) / "bad.json"
            bad.write_text("{broken json", encoding="utf-8")
            res = subprocess.run(
                [sys.executable, str(CLI_PATH), "import", str(bad), "--validate-only"],
                capture_output=True, text=True,
            )
            self.assertNotEqual(res.returncode, 0)

    def test_find_web_root_locates_index_html(self) -> None:
        web_root = self.cli.find_web_root()
        self.assertTrue((web_root / "index.html").is_file())

    def test_html_contains_core_controls_safety_guard_and_json_presets(self) -> None:
        html = HTML_PATH.read_text(encoding="utf-8")
        for needle in [
            "NOISE SHIELD",
            "NOISE SHIELD v1.1.0",
            "ENGAGE SHIELD",
            "Leaf Blower Shield",
            "buildSeamlessStereoBuffer",
            "buildRainDropletsBuffer",
            "autoSculptEqFromRoom",
            "navigator.mediaSession",
            "HEALTH &amp; VENTILATION BRIEFING",
            "Gas Stove Emissions",
            "2-Stroke Exhaust",
            "safetyGuard",
            "safetyTrimGain",
            "updateSafetyMeters",
            "exportPresetJson",
            "importPresetJson",
            "noise-shield-preset/v1",
        ]:
            self.assertIn(needle, html)

    def test_inline_script_parses_cleanly_with_deno_or_node(self) -> None:
        html = HTML_PATH.read_text(encoding="utf-8")
        scripts = re.findall(r"<script>([\s\S]*?)</script>", html)
        self.assertEqual(len(scripts), 1)
        js = scripts[0]
        if shutil.which("deno"):
            cmd = ["deno", "eval", "new Function(Deno.args[0]); console.log('JS_OK');", js]
        elif shutil.which("node"):
            cmd = ["node", "-e", "new Function(process.argv[1]); console.log('JS_OK');", js]
        else:
            self.skipTest("Neither deno nor node is installed")
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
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
