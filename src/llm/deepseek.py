"""
DeepSeek API 客户端

使用 OpenAI SDK (DeepSeek API 兼容 OpenAI 格式)
根据官方文档: https://api-docs.deepseek.com/zh-cn/
"""

from openai import OpenAI
from typing import List, Dict, Optional
from dataclasses import dataclass
import json


@dataclass
class FunctionCall:
    """函数调用"""
    name: str
    arguments: str

    def get(self, key: str, default=None):
        """解析并获取参数"""
        try:
            args_dict = json.loads(self.arguments)
            return args_dict.get(key, default)
        except:
            return default


@dataclass
class ToolCall:
    """工具调用"""
    id: str
    type: str
    function: FunctionCall


@dataclass
class Message:
    """消息对象"""
    role: str
    content: str
    stop_reason: Optional[str] = None
    tool_calls: Optional[List[ToolCall]] = None

    @classmethod
    def from_openai_response(cls, response):
        """从 OpenAI 响应创建消息对象"""
        choice = response.choices[0]

        tool_calls = None
        if choice.finish_reason == "tool_calls":
            tool_calls = []
            for tc in choice.message.tool_calls or []:
                tool_calls.append(ToolCall(
                    id=tc.id,
                    type=tc.type,
                    function=FunctionCall(
                        name=tc.function.name,
                        arguments=tc.function.arguments
                    )
                ))

        return cls(
            role="assistant",
            content=choice.message.content or "",
            stop_reason=choice.finish_reason,
            tool_calls=tool_calls
        )


class DeepSeekClient:
    """
    DeepSeek API 客户端

    使用 OpenAI SDK (DeepSeek API 兼容 OpenAI 格式)
    官方文档: https://api-docs.deepseek.com/zh-cn/
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.deepseek.com",
        model: str = "deepseek-chat"
    ):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model

        # 使用 OpenAI SDK
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url
        )

    async def chat(
        self,
        messages: List[Dict],
        system_prompt: str = None,
        tools: List[Dict] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096
    ) -> Message:
        """
        发送聊天请求

        Args:
            messages: 消息历史
            system_prompt: 系统提示词
            tools: 可用的工具列表 (Function Calling)
            temperature: 温度参数
            max_tokens: 最大 token 数

        Returns:
            响应消息
        """
        # 构建消息列表
        chat_messages = []

        if system_prompt:
            chat_messages.append({
                "role": "system",
                "content": system_prompt
            })

        chat_messages.extend(messages)

        kwargs = {
            "model": self.model,
            "messages": chat_messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }

        if tools:
            kwargs["tools"] = tools

        try:
            response = self.client.chat.completions.create(**kwargs)
            return Message.from_openai_response(response)

        except Exception as e:
            # 错误处理
            raise Exception(f"DeepSeek API error: {str(e)}")
