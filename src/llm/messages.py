"""
消息处理工具

处理消息格式转换、Token 计算等
"""

from typing import List, Dict


class MessageProcessor:
    """消息处理器"""

    @staticmethod
    def format_messages(messages: List[Dict]) -> List[Dict]:
        """
        格式化消息列表

        Args:
            messages: 原始消息列表

        Returns:
            格式化后的消息列表
        """
        formatted = []
        for msg in messages:
            formatted.append({
                "role": msg.get("role", "user"),
                "content": msg.get("content", "")
            })
        return formatted

    @staticmethod
    def estimate_tokens(text: str) -> int:
        """
        估算 token 数量

        Args:
            text: 文本内容

        Returns:
            估算的 token 数
        """
        # 简单估算：约 4 字符 = 1 token (中文约 1.5 字 = 1 token)
        # 更精确的计算需要使用 tiktoken
        chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
        other_chars = len(text) - chinese_chars

        return int(chinese_chars / 1.5 + other_chars / 4)
