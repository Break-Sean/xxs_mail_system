"""主控制引擎 - 编排数据获取、LLM 分析、邮件发送的完整流程"""
import json
import logging
from datetime import datetime

from config.settings import settings
from core.mailer import Mailer
from core.scheduler import TaskScheduler
from llm.analyzer import ContentAnalyzer
from sources.base import BaseSource
from sources.file_source import FileSource
from sources.registry import create_sources

logger = logging.getLogger(__name__)


class Engine:
    """
    AI 邮件系统核心引擎。

    职责：
    1. 从数据源读取结构化内容
    2. 调用 LLM 分析内容（摘要、重要性评级）
    3. 若重要性达标，渲染邮件模板并发送
    4. 支持定时调度运行
    """

    def __init__(self) -> None:
        self.mailer = Mailer()
        self.analyzer = ContentAnalyzer()
        self.scheduler = TaskScheduler()
        self.sources: list[BaseSource] = []

    def register_source(self, source: BaseSource) -> None:
        """注册数据源"""
        self.sources.append(source)
        logger.info("Registered source: %s", source.name)

    def _load_sources(self) -> None:
        """
        加载数据源，优先级：
        1. data/config.json 中显式配置的数据源
        2. 回退：自动扫描 data 目录下的文件
        """
        if self.sources:
            return  # 已手动注册，不重复加载

        config_path = settings.DATA_DIR / "config.json"
        if config_path.exists():
            try:
                with config_path.open("r", encoding="utf-8") as f:
                    config = json.load(f)
                registered = create_sources(config)
                self.sources.extend(registered)
                logger.info("Loaded %d sources from config.json", len(registered))
            except Exception as exc:
                logger.error("Failed to load config.json: %s", exc)

        # 回退：自动扫描 data 目录
        if not self.sources:
            self._load_default_sources()

    def _load_default_sources(self) -> None:
        """自动加载 data 目录下的 JSON/CSV 文件作为默认数据源"""
        data_dir = settings.DATA_DIR
        if not data_dir.exists():
            data_dir.mkdir(parents=True, exist_ok=True)
            logger.info("Created data directory: %s", data_dir)
            return

        for file_path in data_dir.iterdir():
            if file_path.suffix.lower() in (".json", ".csv", ".txt"):
                self.register_source(FileSource(str(file_path)))

    def _fetch_and_analyze(self) -> dict:
        """
        从所有数据源获取内容，并汇总分析。
        返回：{源名称: 分析结果} 的字典
        """
        results = {}
        for source in self.sources:
            raw = source.fetch()
            if raw is None:
                continue
            # 转为 JSON 字符串传给 LLM
            content_str = json.dumps(raw, ensure_ascii=False, indent=2) if not isinstance(raw, str) else raw
            analysis = self.analyzer.analyze(content_str)
            if analysis:
                results[source.name] = analysis
        return results

    def _send_digest(self, results: dict) -> bool:
        """
        根据分析结果发送汇总邮件。
        若所有内容重要性均为「低」，可选择不发送（当前策略：始终发送，但标注）。
        """
        if not results:
            logger.info("No data to send, skipping mail.")
            return False

        today = datetime.now().strftime("%Y-%m-%d")
        subject = f"每日 AI 摘要 {today}"

        # 构建邮件正文（Markdown 风格，模板中会渲染为 HTML）
        body_lines = [f"<h3>📅 {today} 数据汇总</h3>"]
        for source_name, analysis in results.items():
            importance = analysis.get("importance", "中")
            color = {"高": "#e74c3c", "中": "#f39c12", "低": "#27ae60"}.get(importance, "#999")
            body_lines.append(f"<h4>▶ {source_name}</h4>")
            body_lines.append(f"<p><strong>重要性：</strong><span style='color:{color};'>{importance}</span></p>")
            body_lines.append(f"<p><strong>摘要：</strong>{analysis.get('summary', '')}</p>")
            if analysis.get("key_points"):
                body_lines.append("<ul>")
                for pt in analysis["key_points"]:
                    body_lines.append(f"<li>{pt}</li>")
                body_lines.append("</ul>")
            if analysis.get("suggested_action"):
                body_lines.append(f"<p><strong>建议：</strong>{analysis['suggested_action']}</p>")
            body_lines.append("<hr>")

        body_html = "\n".join(body_lines)

        return self.mailer.send(
            subject=subject,
            body="请查看 HTML 版本",
            context={"title": subject, "body": body_html},
            template="default.html",
            is_html=True,
        )

    def run_once(self) -> None:
        """单次执行完整流程"""
        logger.info("Engine run_once started")
        self._load_sources()
        results = self._fetch_and_analyze()
        self._send_digest(results)
        logger.info("Engine run_once completed")

    def run_daemon(self) -> None:
        """常驻模式：启动调度器，每日定时执行"""
        self._load_sources()

        self.scheduler.add_daily_job(self.run_once, job_id="ai_mail_daily")
        self.scheduler.start()

        logger.info("Daemon mode started. Press Ctrl+C to stop.")
        try:
            # 保持主线程存活
            import time
            while True:
                time.sleep(1)
        except (KeyboardInterrupt, SystemExit):
            self.scheduler.shutdown()
            logger.info("Daemon stopped.")
