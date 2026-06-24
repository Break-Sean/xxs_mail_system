"""内容分析器 - 使用大模型对结构化内容进行摘要、重要性评级"""
import logging
import json
from typing import Optional

from llm.client import LLMClient

logger = logging.getLogger(__name__)


class ContentAnalyzer:
    """
    对输入的结构化数据进行 AI 分析，输出：
    - 摘要/总结
    - 重要性评级（高/中/低）
    - 关键信息提取
    """

    SYSTEM_PROMPT = """你是一位信息分析助手。请对用户提供的结构化数据进行分析和总结。

要求：
1. 给出简洁的中文摘要（不超过 200 字）
2. 判断信息重要性：高 / 中 / 低
3. 提取关键信息点（用 bullet points）
4. 返回严格的 JSON 格式，不要包含其他文字

输出格式示例：
{
  "summary": "摘要内容",
  "importance": "高",
  "key_points": ["要点1", "要点2"],
  "suggested_action": "建议采取的行动"
}"""

    def __init__(self) -> None:
        self.client = LLMClient()

    def analyze(self, content: str) -> Optional[dict]:
        """
        分析内容并返回结构化结果。

        :param content: 需要分析的文本或 JSON 字符串
        :return: 解析后的 dict，失败时返回 None
        """
        response = self.client.chat(self.SYSTEM_PROMPT, content)
        if not response:
            return None

        # 尝试提取 JSON（模型可能包裹在 markdown code block 中）
        raw = response.strip()
        if raw.startswith("```json"):
            raw = raw[7:]
        if raw.startswith("```"):
            raw = raw[3:]
        if raw.endswith("```"):
            raw = raw[:-3]
        raw = raw.strip()

        try:
            result = json.loads(raw)
            logger.info("Content analyzed | importance=%s", result.get("importance", "未知"))
            return result
        except json.JSONDecodeError as exc:
            logger.error("Failed to parse LLM response as JSON: %s | raw=%s", exc, raw[:200])
            # 返回一个降级结果，避免流程中断
            return {
                "summary": raw[:500],
                "importance": "中",
                "key_points": ["解析异常，以下为原始内容片段"],
                "suggested_action": "人工复核",
            }
