"""邮件发送模块 - 基于 smtplib 的 SMTP 发送器，支持 HTML 和多收件人"""
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path
from typing import List, Union

from jinja2 import Environment, FileSystemLoader, select_autoescape

from config.settings import settings

logger = logging.getLogger(__name__)


class Mailer:
    """SMTP 邮件发送器，支持 Jinja2 模板渲染"""

    def __init__(self) -> None:
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.mail_from = settings.MAIL_FROM or self.smtp_user

        # 初始化 Jinja2 模板环境
        templates_dir = settings.TEMPLATES_DIR
        if not templates_dir.exists():
            templates_dir.mkdir(parents=True, exist_ok=True)
        self.jinja = Environment(
            loader=FileSystemLoader(str(templates_dir)),
            autoescape=select_autoescape(["html", "xml"]),
        )

    def _render_template(self, template_name: str, context: dict) -> str:
        """渲染 Jinja2 模板"""
        try:
            template = self.jinja.get_template(template_name)
        except Exception:
            # 若模板不存在，使用内联默认模板
            logger.warning("Template %s not found, using default inline template", template_name)
            return self._default_html(context)
        return template.render(**context)

    @staticmethod
    def _default_html(context: dict) -> str:
        """内联默认 HTML 模板（兜底）"""
        title = context.get("title", "AI 邮件通知")
        body = context.get("body", "")
        return f"""<!DOCTYPE html>
<html>
<head><meta charset="UTF-8"><title>{title}</title></head>
<body style="font-family:Arial,sans-serif; line-height:1.6; color:#333;">
    <h2 style="color:#2c3e50;">{title}</h2>
    <div>{body}</div>
    <hr style="border:none; border-top:1px solid #ddd; margin:20px 0;">
    <p style="font-size:12px; color:#999;">由 AI-Mail-System 自动生成</p>
</body>
</html>"""

    def send(
        self,
        subject: str,
        body: str = "",
        to_addrs: Union[str, List[str]] = None,
        template: str = "default.html",
        context: dict = None,
        is_html: bool = True,
    ) -> bool:
        """
        发送邮件

        :param subject: 邮件主题
        :param body: 纯文本正文（模板渲染失败时作为 fallback）
        :param to_addrs: 收件人地址，默认取 settings.MAIL_TO
        :param template: Jinja2 模板文件名
        :param context: 模板渲染上下文
        :param is_html: 是否发送 HTML 格式
        :return: 是否发送成功
        """
        if to_addrs is None:
            to_addrs = settings.MAIL_TO
        if isinstance(to_addrs, str):
            to_addrs = [addr.strip() for addr in to_addrs.split(",")]

        context = context or {}
        context.setdefault("title", subject)
        context.setdefault("body", body)

        if is_html:
            html_content = self._render_template(template, context)
            msg = MIMEMultipart("alternative")
            msg.attach(MIMEText(body, "plain", "utf-8"))
            msg.attach(MIMEText(html_content, "html", "utf-8"))
        else:
            msg = MIMEText(body, "plain", "utf-8")

        prefix = settings.MAIL_SUBJECT_PREFIX
        msg["Subject"] = f"{prefix} {subject}" if prefix else subject
        msg["From"] = self.mail_from
        msg["To"] = ", ".join(to_addrs)

        try:
            with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=30) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.sendmail(self.mail_from, to_addrs, msg.as_string())
            logger.info("Mail sent to %s | Subject: %s", to_addrs, msg["Subject"])
            return True
        except smtplib.SMTPException as exc:
            logger.error("SMTP error: %s", exc)
            return False
        except Exception as exc:
            logger.error("Unexpected mail error: %s", exc)
            return False
