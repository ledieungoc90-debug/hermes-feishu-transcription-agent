from pathlib import Path
import os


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
    print("Bridge configuration saved securely to .env.local")


if __name__ == "__main__":
    main()
