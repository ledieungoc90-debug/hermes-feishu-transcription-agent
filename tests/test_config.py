from pathlib import Path

import pytest
from pydantic import ValidationError

from transcription_agent.config import Settings


def valid_environment(tmp_path: Path) -> dict[str, str]:
    return {
        "FEISHU_APP_ID": "cli_test_app",
        "FEISHU_APP_SECRET": "test-secret-value",
        "HERMES_API_URL": "http://127.0.0.1:8643/v1",
        "HERMES_API_KEY": "a" * 64,
        "HERMES_MODEL_ID": "audio-video-transcription",
        "BRIDGE_DB_PATH": str(tmp_path / "bridge.sqlite3"),
    }


def test_missing_secrets_are_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in valid_environment(Path("data")):
        monkeypatch.delenv(name, raising=False)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_non_loopback_hermes_url_is_rejected(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    environment = valid_environment(tmp_path)
    environment["HERMES_API_URL"] = "http://0.0.0.0:8643/v1"
    for name, value in environment.items():
        monkeypatch.setenv(name, value)

    with pytest.raises(ValidationError, match="127.0.0.1"):
        Settings(_env_file=None)


def test_placeholder_secret_is_rejected(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    environment = valid_environment(tmp_path)
    environment["FEISHU_APP_SECRET"] = "replace_me"
    for name, value in environment.items():
        monkeypatch.setenv(name, value)

    with pytest.raises(ValidationError, match="placeholder"):
        Settings(_env_file=None)


def test_valid_environment_loads_settings(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    environment = valid_environment(tmp_path)
    for name, value in environment.items():
        monkeypatch.setenv(name, value)

    settings = Settings(_env_file=None)

    assert settings.hermes_api_url == "http://127.0.0.1:8643/v1"
    assert settings.bridge_db_path == tmp_path / "bridge.sqlite3"
    assert settings.feishu_app_secret.get_secret_value() == "test-secret-value"
