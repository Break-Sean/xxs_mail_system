# AI 智能邮件系统 (AI-Mail-System)

> 一个基于 Python 的自动化邮件系统，支持 **GitHub Actions 定时运行**、大模型内容分析、插件化数据源扩展。

---

## 核心特性

| 特性 | 实现方案 |
|------|---------|
| ⏰ 定时发送邮件 | GitHub Actions Cron + 本地常驻双模式 |
| 🤖 AI 内容分析 | 支持 OpenAI / Kimi / DeepSeek 等兼容接口 |
| 🔌 插件化数据源 | 新增数据源只需继承 `BaseSource` + 注册一行 |
| 🔒 安全配置 | 敏感信息通过 GitHub Secrets 管理，绝不入代码 |
| 📦 零成本运行 | GitHub Actions 免费额度足够每日运行 |

---

## 一、目录结构

```
ai-mail-system/
├── .github/
│   └── workflows/
│       └── daily-mail.yml      # GitHub Actions 定时工作流
├── config/
│   ├── __init__.py
│   └── settings.py            # 配置管理（环境变量 + 默认值）
├── core/
│   ├── __init__.py
│   ├── scheduler.py           # APScheduler 定时调度（本地模式）
│   ├── mailer.py              # SMTP 邮件发送器
│   └── engine.py              # 主控制引擎（编排完整流程）
├── llm/
│   ├── __init__.py
│   ├── client.py              # 大模型 HTTP 客户端
│   └── analyzer.py            # 内容分析与摘要生成
├── sources/
│   ├── __init__.py
│   ├── base.py                # 数据源抽象基类
│   ├── registry.py            # 数据源注册中心（插件化管理）
│   ├── file_source.py         # 文件数据源（JSON/CSV）
│   └── api_source.py          # HTTP API 数据源示例
├── templates/
│   └── default.html           # 默认邮件模板（Jinja2）
├── data/
│   ├── config.json            # 数据源配置文件（推荐方式）
│   └── demo.json              # 示例数据
├── .env.example               # 环境变量模板（不上传 GitHub）
├── .gitignore                 # 忽略敏感文件
├── requirements.txt           # Python 依赖
├── README.md                  # 本文档
├── main.py                    # 本地常驻模式入口
└── run_once.py                # 单次运行入口（GitHub Actions 使用）
```

---

## 二、快速部署到 GitHub（推荐）

### 步骤 1：创建 GitHub 仓库

1. 在 GitHub 上新建一个空仓库（如 `ai-mail-system`）
2. 将本项目代码 push 到仓库：

```bash
cd ai-mail-system
git init
git add .
git commit -m "init: AI mail system"
git branch -M main
git remote add origin https://github.com/你的用户名/ai-mail-system.git
git push -u origin main
```

### 步骤 2：配置 GitHub Secrets（敏感信息）

在仓库页面 → **Settings → Secrets and variables → Actions → New repository secret**，依次添加：

| Secret 名称 | 说明 | 示例 |
|------------|------|------|
| `SMTP_HOST` | SMTP 服务器地址 | `smtp.gmail.com` |
| `SMTP_PORT` | SMTP 端口 | `587` |
| `SMTP_USER` | 发件邮箱 | `your@gmail.com` |
| `SMTP_PASSWORD` | 应用专用密码 | `xxxx xxxx xxxx xxxx` |
| `MAIL_FROM` | 发件人显示 | `your@gmail.com` |
| `MAIL_TO` | 收件人地址 | `recipient@example.com` |
| `LLM_API_KEY` | 大模型 API Key | `sk-xxxxxxxx` |
| `LLM_BASE_URL` | 模型接口地址 | `https://api.openai.com/v1` |
| `LLM_MODEL` | 模型名称 | `gpt-4o-mini` |
| `LLM_MAX_TOKENS` | 最大输出长度 | `4096` |
| `LLM_TEMPERATURE` | 温度参数 | `0.7` |

> ⚠️ **重要**：`SMTP_PASSWORD` 不是邮箱登录密码，而是「应用专用密码」。Gmail 用户需开启两步验证后在 Google 账户设置中生成。

### 步骤 3：验证运行

1. 进入仓库 → **Actions** 标签页
2. 点击左侧 **Daily AI Mail** 工作流
3. 点击右侧 **Run workflow** → 手动触发一次
4. 等待约 1-2 分钟，检查你的收件箱

### 步骤 4：查看定时运行记录

GitHub Actions 已配置为：
- **每天 UTC 01:00 自动运行**（对应北京时间 09:00）
- 每次 push 到 `main` 分支也会自动触发（便于测试）
- 运行日志保留 7 天，可在 Actions 页面查看

---

## 三、本地开发调试

### 环境准备

```bash
# 安装依赖
pip install -r requirements.txt

# 复制环境变量模板
cp .env.example .env
# 编辑 .env 填入真实配置（本地开发使用）
```

### 运行方式

```bash
# 单次运行（测试用）
python run_once.py

# 常驻后台（本地服务器）
python main.py
```

---

## 四、如何扩展功能（插件化数据源）

这是本项目设计的核心优势：**新增数据源只需要 3 步，不需要修改引擎核心代码。**

### 扩展步骤

**第 1 步：创建新数据源类**

在 `sources/` 下新建文件，继承 `BaseSource`：

```python
# sources/rss_source.py
import logging
from typing import Any

from sources.base import BaseSource

logger = logging.getLogger(__name__)

class RSSSource(BaseSource):
    """RSS 订阅数据源"""

    def __init__(self, feed_url: str) -> None:
        self.feed_url = feed_url

    @property
    def name(self) -> str:
        return f"RSS({self.feed_url})"

    def fetch(self) -> Any:
        # 实现 RSS 抓取逻辑
        # 返回 dict / list / str 均可
        return {"feed": self.feed_url, "items": []}
```

**第 2 步：注册到数据源中心**

编辑 `sources/registry.py`，在 `BUILTIN_SOURCES` 中添加一行：

```python
from sources.rss_source import RSSSource

BUILTIN_SOURCES = {
    "file": FileSource,
    "api": APISource,
    "rss": RSSSource,   # ← 新增这一行
}
```

**第 3 步：在配置中启用**

编辑 `data/config.json`：

```json
{
    "sources": [
        {"type": "file", "file_path": "data/demo.json"},
        {"type": "rss", "feed_url": "https://example.com/feed.xml"}
    ]
}
```

**完成！** 推送代码到 GitHub，下次运行自动生效。

### 扩展示例参考

| 数据源类型 | 文件 | 关键参数 |
|-----------|------|---------|
| 本地文件 | `file_source.py` | `file_path` |
| HTTP API | `api_source.py` | `url`, `headers` |
| RSS 订阅 | 按上述模板自定义 | `feed_url` |
| 数据库 | 按上述模板自定义 | `connection_string`, `query` |
| 企业微信 | 按上述模板自定义 | `webhook_url` |

---

## 五、配置详解

### 环境变量（本地 .env / GitHub Secrets）

```env
# ============ 邮件配置 ============
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
MAIL_FROM=your-email@gmail.com
MAIL_TO=recipient@example.com

# ============ 大模型配置 ============
LLM_API_KEY=sk-xxxxxxxxxxxxxxxx
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
LLM_MAX_TOKENS=4096
LLM_TEMPERATURE=0.7

# ============ 调度配置（本地模式） ============
SCHEDULE_HOUR=9
SCHEDULE_MINUTE=0
SCHEDULE_TIMEZONE=Asia/Shanghai

# ============ 系统配置 ============
LOG_LEVEL=INFO
DATA_DIR=./data
```

### 数据源配置（data/config.json）

```json
{
    "sources": [
        {"type": "file", "file_path": "data/demo.json"},
        {"type": "api", "url": "https://api.example.com/data", "headers": {"Authorization": "Bearer xxx"}}
    ]
}
```

> 如果不配置 `config.json`，引擎会自动扫描 `data/` 目录下的 `.json` / `.csv` / `.txt` 文件。

---

## 六、邮件效果预览

系统发送的邮件包含：
- 📅 日期标识
- 📊 各数据源的分析结果（按重要性分色标注：🔴高 / 🟡中 / 🟢低）
- 📝 AI 生成的摘要
- 🔑 关键信息提取
- 💡 建议行动

邮件采用 HTML 模板渲染，排版美观，适配手机和电脑端阅读。

---

## 七、常见问题

**Q：GitHub Actions 免费额度够用吗？**  
A：够用。GitHub Actions 免费用户每月 2000 分钟，单次运行约 1-2 分钟，每月 30 次仅需 30-60 分钟。

**Q：如何修改定时时间？**  
A：编辑 `.github/workflows/daily-mail.yml` 中的 `cron` 字段。`0 1 * * *` 表示 UTC 01:00（北京时间 09:00），如需改为 UTC 22:00（北京时间 06:00），改为 `0 22 * * *`。

**Q：如何临时关闭自动运行？**  
A：进入 GitHub Actions 页面 → 点击 `Daily AI Mail` → 右上角 `...` → `Disable workflow`。

**Q：如何添加多个收件人？**  
A：在 `MAIL_TO` 中用逗号分隔，如 `alice@example.com,bob@example.com`。

**Q：数据源支持哪些格式？**  
A：
- 文件：`JSON`、`CSV`、`TXT`
- API：返回 `JSON` 的 HTTP 接口
- 自定义：任何继承 `BaseSource` 的实现

---

## 八、技术栈

| 组件 | 选型 |
|------|------|
| 语言 | Python 3.10+ |
| 定时调度 | GitHub Actions Cron / APScheduler |
| 邮件发送 | smtplib + Jinja2 HTML 模板 |
| 大模型 | OpenAI 兼容 API（OpenAI / Kimi / DeepSeek） |
| 配置管理 | python-dotenv + 环境变量 |
| 日志 | logging 标准库 |

---

## 九、本地其他部署方式

### 方案 A：Linux 守护进程（systemd）

```ini
# /etc/systemd/system/ai-mail.service
[Unit]
Description=AI Mail System
After=network.target

[Service]
Type=simple
WorkingDirectory=/opt/ai-mail-system
ExecStart=/usr/bin/python3 /opt/ai-mail-system/main.py
Restart=always
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
```

### 方案 B：Docker 容器

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "main.py"]
```

### 方案 C：Windows 计划任务

创建基本任务 → 每天触发 → 执行 `python run_once.py`。

---

*生成时间：2026-06-23*
