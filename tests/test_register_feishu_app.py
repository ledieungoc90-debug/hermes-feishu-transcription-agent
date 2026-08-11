from pathlib import Path

from scripts.register_feishu_app import (
    registration_options,
    save_credentials,
    save_registration_url,
)


def test_registration_uses_minimal_message_permissions() -> None:
    options = registration_options()

    assert options["create_only"] is True
    assert options["app_preset"] == {
        "name": "音视频转录 Agent",
        "desc": "Hermes 音视频转录助手",
    }
    assert options["addons"] == {
        "preset": False,
        "scopes": {
            "tenant": ["im:message", "im:message:send_as_bot"],
        },
        "events": {"items": {"tenant": ["im.message.receive_v1"]}},
    }


def test_credentials_are_written_without_printing_or_duplicate_keys(
    tmp_path: Path,
) -> None:
    destination = tmp_path / ".env.local"
    destination.write_text("HERMES_API_URL=http://127.0.0.1:8643/v1\n", encoding="utf-8")

    save_credentials(destination, "cli_test", "secret_test")
    save_credentials(destination, "cli_updated", "secret_updated")

    lines = destination.read_text(encoding="utf-8").splitlines()
    assert lines.count("FEISHU_APP_ID=cli_updated") == 1
    assert lines.count("FEISHU_APP_SECRET=secret_updated") == 1
    assert not any("cli_test" in line or "secret_test" in line for line in lines)


def test_registration_url_is_saved_for_the_launcher(tmp_path: Path) -> None:
    destination = tmp_path / ".feishu-registration-url"

    save_registration_url(destination, "https://open.feishu.cn/page/launcher?ticket=x")

    assert destination.read_text(encoding="utf-8") == (
        "https://open.feishu.cn/page/launcher?ticket=x"
    )
