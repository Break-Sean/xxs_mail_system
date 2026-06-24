"""常驻模式入口 - 启动调度器，后台定时执行"""
import logging
import sys
from pathlib import Path

# 将项目根目录加入 PYTHONPATH
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import settings
from core.engine import Engine


def setup_logging() -> None:
    """配置日志输出到文件和控制台"""
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    log_dir = settings.LOGS_DIR
    log_dir.mkdir(parents=True, exist_ok=True)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # 文件 Handler
    file_handler = logging.FileHandler(log_dir / "ai_mail.log", encoding="utf-8")
    file_handler.setLevel(log_level)
    file_handler.setFormatter(formatter)

    # 控制台 Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)


def main():
    setup_logging()

    # 校验必填配置
    missing = settings.validate()
    if missing:
        logging.getLogger(__name__).error("Missing required config: %s", ", ".join(missing))
        sys.exit(1)

    engine = Engine()
    engine.run_daemon()


if __name__ == "__main__":
    main()
