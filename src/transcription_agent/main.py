import logging

from .config import Settings
from .feishu_bridge import run_bridge


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    run_bridge(Settings())


if __name__ == "__main__":
    main()
