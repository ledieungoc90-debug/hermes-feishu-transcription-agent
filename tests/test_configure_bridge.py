from pathlib import Path

from scripts.configure_bridge import sync_feishu_credentials


def test_sync_feishu_credentials_preserves_existing_hermes_values(tmp_path: Path) -> None:
    destination = tmp_path / ".env"
    destination.write_text("API_SERVER_KEY=keep-me\nFEISHU_APP_ID=old\n", encoding="utf-8")

    sync_feishu_credentials(destination, "cli_new", "secret_new")

    lines = destination.read_text(encoding="utf-8").splitlines()
    assert "API_SERVER_KEY=keep-me" in lines
    assert lines.count("FEISHU_APP_ID=cli_new") == 1
    assert lines.count("FEISHU_APP_SECRET=secret_new") == 1
    assert not any(line == "FEISHU_APP_ID=old" for line in lines)
