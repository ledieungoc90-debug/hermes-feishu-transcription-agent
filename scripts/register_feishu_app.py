from __future__ import annotations

import os
import tempfile
import webbrowser
from pathlib import Path
from typing import Any

import lark_oapi as lark


def registration_options() -> dict[str, Any]:
    return {
        "create_only": True,
        "app_preset": {
            "name": "音视频转录 Agent",
            "desc": "Hermes 音视频转录助手",
        },
        "addons": {
            "preset": False,
            "scopes": {
                "tenant": ["im:message", "im:message:send_as_bot"],
            },
            "events": {"items": {"tenant": ["im.message.receive_v1"]}},
        },
    }


def save_credentials(destination: Path, app_id: str, app_secret: str) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    existing = destination.read_text(encoding="utf-8").splitlines() if destination.exists() else []
    retained = [
        line
        for line in existing
        if not line.startswith("FEISHU_APP_ID=")
        and not line.startswith("FEISHU_APP_SECRET=")
    ]
    retained.extend(
        [
            f"FEISHU_APP_ID={app_id}",
            f"FEISHU_APP_SECRET={app_secret}",
        ]
    )

    handle, temporary_name = tempfile.mkstemp(
        dir=destination.parent, prefix=".env_local_", suffix=".tmp"
    )
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as temporary:
            temporary.write("\n".join(retained) + "\n")
            temporary.flush()
            os.fsync(temporary.fileno())
        os.replace(temporary_name, destination)
    except BaseException:
        try:
            os.unlink(temporary_name)
        except OSError:
            pass
        raise


def save_registration_url(destination: Path, url: str) -> None:
    destination.write_text(url, encoding="utf-8")


def main() -> None:
    repository_root = Path(__file__).resolve().parents[1]
    registration_url_path = repository_root / ".feishu-registration-url"

    def open_confirmation(info: dict[str, Any]) -> None:
        url = str(info["url"])
        save_registration_url(registration_url_path, url)
        print("飞书授权页面已打开；如未自动打开，请复制以下地址：")
        print(url)
        webbrowser.open(url)

    result = lark.register_app(on_qr_code=open_confirmation, **registration_options())
    app_id = str(result["client_id"])
    app_secret = str(result["client_secret"])
    destination = repository_root / ".env.local"
    save_credentials(destination, app_id, app_secret)
    print(f"飞书应用已创建：{app_id}")
    print(f"凭据已安全保存到：{destination}")


if __name__ == "__main__":
    main()
