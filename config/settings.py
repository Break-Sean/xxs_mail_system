"""配置管理模块 - 统一读取环境变量与 .env 文件"""
import os
from pathlib import Path
from dotenv import load_dotenv

# 加载 .env 文件（若存在）
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

class Settings:
    """集中管理所有配置项，支持环境变量覆盖"""

    # 邮件配置
    SMTP_HOST: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER: str = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
    MAIL_FROM: str = os.getenv("MAIL_FROM", "")
    MAIL_TO: str = os.getenv("MAIL_TO", "")
    MAIL_SUBJECT_PREFIX: str = os.getenv("MAIL_SUBJECT_PREFIX", "[AI-Mail]")

    # 大模型配置
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "")
    LLM_BASE_URL: str = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    LLM_MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "4096"))
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.7"))

    # 调度配置
    SCHEDULE_HOUR: int = int(os.getenv("SCHEDULE_HOUR", "9"))
    SCHEDULE_MINUTE: int = int(os.getenv("SCHEDULE_MINUTE", "0"))
    SCHEDULE_TIMEZONE: str = os.getenv("SCHEDULE_TIMEZONE", "Asia/Shanghai")

    # 系统配置
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    DATA_DIR: Path = Path(os.getenv("DATA_DIR", "./data"))
    LOGS_DIR: Path = Path(os.getenv("LOGS_DIR", "./logs"))
    TEMPLATES_DIR: Path = Path(os.getenv("TEMPLATES_DIR", "./templates"))

    # 运行模式
    RUN_MODE: str = os.getenv("RUN_MODE", "daemon")  # daemon | once

    @classmethod
    def validate(cls) -> list[str]:
        """返回缺失的必填配置项"""
        missing = []
        if not cls.SMTP_USER or not cls.SMTP_PASSWORD:
            missing.append("SMTP_USER / SMTP_PASSWORD")
        if not cls.MAIL_TO:
            missing.append("MAIL_TO")
        if not cls.LLM_API_KEY:
            missing.append("LLM_API_KEY")
        return missing

settings = Settings()
