from pathlib import Path
import os


def sync_feishu_credentials(destination: Path, app_id: str, app_secret: str) -> None:
    lines = destination.read_text(encoding="utf-8").splitlines() if destination.exists() else []
    lines = [
        line
        for line in lines
        if not line.startswith("FEISHU_APP_ID=")
        and not line.startswith("FEISHU_APP_SECRET=")
    ]
    lines.extend((f"FEISHU_APP_ID={app_id}", f"FEISHU_APP_SECRET={app_secret}"))
    destination.parent.mkdir(parents=True, exist_ok=True)
    temp = destination.with_suffix(".tmp")
    temp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    temp.replace(destination)


def main() -> None:
    repo_env = Path(".env.local")
    hermes_env = Path(os.environ["LOCALAPPDATA"]) / "hermes-audio-video-transcription" / "profiles" / "audio-video-transcription" / ".env"
    values = {}
    for path in (repo_env, hermes_env):
        for line in path.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                values[key] = value
    required = {"FEISHU_APP_ID", "FEISHU_APP_SECRET", "API_SERVER_KEY"}
    missing = required - values.keys()
    if missing:
        raise RuntimeError(f"Missing configuration keys: {sorted(missing)}")
    rendered = [
        f"FEISHU_APP_ID={values['FEISHU_APP_ID']}",
        f"FEISHU_APP_SECRET={values['FEISHU_APP_SECRET']}",
        "HERMES_API_URL=http://127.0.0.1:8643/v1",
        f"HERMES_API_KEY={values['API_SERVER_KEY']}",
        "HERMES_MODEL_ID=audio-video-transcription",
        "BRIDGE_DB_PATH=data/bridge.sqlite3",
    ]
    temp = repo_env.with_suffix(".tmp")
    temp.write_text("\n".join(rendered) + "\n", encoding="utf-8")
    temp.replace(repo_env)
    hermes_root_env = hermes_env.parents[2] / ".env"
    sync_feishu_credentials(
        hermes_root_env,
        values["FEISHU_APP_ID"],
        values["FEISHU_APP_SECRET"],
    )
    print("Bridge configuration saved securely to .env.local")


if __name__ == "__main__":
    main()
