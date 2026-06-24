"""单次运行入口 - 立即执行一次数据获取、分析、发送流程"""
import logging
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import settings
from core.engine import Engine


def setup_logging() -> None:
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def main():
    setup_logging()

    missing = settings.validate()
    if missing:
        logging.getLogger(__name__).error("Missing required config: %s", ", ".join(missing))
        sys.exit(1)

    engine = Engine()
    engine.run_once()


if __name__ == "__main__":
    main()
