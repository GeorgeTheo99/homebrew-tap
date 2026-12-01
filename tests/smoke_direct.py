#!/usr/bin/env python3
"""Installed direct-only setup/update smoke in disposable HOME; no inference.

Explicitly installs public shared resources/dependencies, not gateway/browser
services or model weights. Native credentials below are synthetic fixture data.
"""
import json
import os
from pathlib import Path
import subprocess
import tempfile


def main():
    with tempfile.TemporaryDirectory(prefix="pi-direct-release-") as directory:
        home = Path(directory).resolve()
        env = {k: v for k, v in os.environ.items() if not k.startswith(("PI_", "MODEL_GATEWAY_"))}
        profile = home / "custom-native-profile"
        profile.mkdir(mode=0o700)
        native = {
            "auth.json": '{"test-provider":{"type":"api_key","key":"synthetic-only"},"openai":{"type":"oauth"}}',
            "models.json": '{"providers":{}}',
        }
        for name, content in native.items():
            path = profile / name
            path.write_text(content)
            path.chmod(0o600)
        env.update(HOME=str(home), PI_OFFLINE="1", PYTHONDONTWRITEBYTECODE="1",
                   PI_SHARED_AGENT_DIR=str(profile))
        # A malformed gateway catalog must not be consulted in direct mode.
        aliases = home / ".pi/model-aliases.json"
        aliases.parent.mkdir(mode=0o700)
        aliases.write_text("INVALID GATEWAY CATALOG MUST NOT BE READ")

        def run(*command):
            subprocess.run(command, env=env, check=True, timeout=600)

        run("pi-shared", "setup", "--mode", "direct", "--without-browser", "--yes")
        receipt_path = home / ".config/pi-shared/setup.json"
        receipt = json.loads(receipt_path.read_text())
        assert receipt["status"] == "module-checks-passed"
        assert receipt["mode"] == "direct"
        assert receipt["modules"] == ["pi-shared"]
        assert receipt["services"] == {}
        assert receipt["settings"]["PI_SHARED_DIRECT_ONLY"] == "1"
        assert Path(receipt["agent_dir"]) == profile
        del env["PI_SHARED_AGENT_DIR"]  # Subsequent operations must use saved paths.
        run("pi", "models")
        listing = json.loads(subprocess.check_output(["pi", "models", "--direct", "--json"], env=env, text=True))
        assert [row["alias"] for row in listing["models"]] == ["anthropic", "openai"]
        assert all(row["group"] == "direct" for row in listing["models"])
        assert listing["models"][0]["provider"] == "anthropic"
        run("pi-anthropic", "--help")  # No inference; validates packaged command and enabled route.
        assert json.loads(subprocess.check_output(["pi", "models", "--local", "--json"], env=env, text=True))["models"] == []
        assert "Route: openai/" in subprocess.check_output(["pi", "models", "--verbose"], env=env, text=True)
        run("pi", "--launcher-check")
        run("pi", "openai", "--default")
        expected_default = json.loads((profile / "settings.json").read_text())
        assert expected_default["defaultProvider"] == "openai"
        expected_default["defaultModel"] = "gpt-6-sol"
        (profile / "settings.json").write_text(json.dumps(expected_default))
        listing = json.loads(subprocess.check_output(["pi", "models", "--json"], env=env, text=True))
        openai = next(row for row in listing["models"] if row["alias"] == "openai")
        assert openai["default"] is True
        assert openai["model"] == "gpt-6-sol"
        assert "openai\topenai/gpt-6-sol" in subprocess.check_output(
            ["pi", "--launcher-list"], env=env, text=True)
        assert listing["savedDefault"]["profile"] == str(profile)
        run("pi", "openai", "--set-context=standard")
        selected = json.loads((profile / "models.json").read_text())
        # A fresh profile has no models listed until Pi's first run, so the setting may hold no overrides yet;
        # any it holds are the standard window.
        assert {v["contextWindow"] for provider in ("openai", "openai-codex")
                for v in selected.get("providers", {}).get(provider, {}).get("modelOverrides", {}).values()} <= {272000}
        run("pi-shared", "setup", "--mode", "direct", "--without-browser", "--yes")
        run("pi-shared", "status")
        run("pi-shared", "update", "--modules-only")
        run("pi-shared", "status")
        run("pi", "--launcher-refresh")
        run("pi", "--version")
        after = json.loads(receipt_path.read_text())
        for key in ("mode", "modules", "agent_dir", "cli_file", "settings"):
            assert after[key] == receipt[key], key
        launcher = json.loads(Path(after["cli_file"]).read_text())
        assert launcher["generation"]["args"] == [
            "--direct-only", "--shared-dir", str(Path(after["code_root"]) / "pi-shared"), "--direct-launchers"]
        assert all(not row["gateway"] for row in launcher["routes"].values())
        assert json.loads((profile / "settings.json").read_text()) == expected_default
        assert (profile / "auth.json").read_text() == native["auth.json"]
        models = json.loads((profile / "models.json").read_text())
        assert set(models["providers"]) == {"openai", "openai-codex"}
        for provider in models["providers"].values():
            assert set(provider["modelOverrides"]) == {"gpt-5.6-luna", "gpt-5.6-sol", "gpt-5.6-terra",
                                                       "gpt-6-astra", "gpt-6-luna", "gpt-6-sol"}
            assert all(value == {"contextWindow": 272000} for value in provider["modelOverrides"].values())
        run("pi", "openai", "--set-context=max")
        restored = json.loads((profile / "models.json").read_text())
        assert all(value == {"contextWindow": 872000} for provider in restored["providers"].values()
                   for value in provider["modelOverrides"].values())
        assert aliases.read_text() == "INVALID GATEWAY CATALOG MUST NOT BE READ"
        for path in (home / ".zshrc", home / ".pi-omlx", home / "Library/LaunchAgents",
                     home / ".pi/agent/settings.json", Path(after["code_root"]) / "model-gateway"):
            assert not path.exists(), path
        print("PASS: direct-only setup/update, saved Sol, persistent 272K and 872K ChatGPT subscription modes, native auth preserved")


if __name__ == "__main__":
    main()
