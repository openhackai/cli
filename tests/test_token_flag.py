import json

from click.testing import CliRunner

from openhack_cli.cli import cli


def _runner_env(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    monkeypatch.delenv("OPENHACK_TOKEN", raising=False)
    monkeypatch.delenv("OPENHACK_APP_URL", raising=False)
    monkeypatch.delenv("OPENHACK_DEV", raising=False)
    return tmp_path / "openhack" / "config.json"


def test_token_flag_not_persisted_by_config_set(tmp_path, monkeypatch):
    path = _runner_env(tmp_path, monkeypatch)
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"token": "openhack_stored"}))

    result = CliRunner().invoke(
        cli,
        ["--token", "openhack_oneoff", "config", "set", "app_url", "https://example.test"],
    )

    assert result.exit_code == 0, result.output
    data = json.loads(path.read_text())
    assert data["app_url"] == "https://example.test"
    assert data["token"] == "openhack_stored"


def test_token_flag_overrides_env_token(tmp_path, monkeypatch):
    _runner_env(tmp_path, monkeypatch)
    monkeypatch.setenv("OPENHACK_TOKEN", "openhack_env")

    result = CliRunner().invoke(cli, ["--token", "openhack_oneoff", "auth", "token"])

    assert result.exit_code == 0, result.output
    assert result.output.strip() == "openhack_oneoff"
