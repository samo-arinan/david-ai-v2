"""LLM interface using Claude API"""

import os
from anthropic import Anthropic
from typing import List, Dict


class LLM:
    """Claude API interface for conversations and phrase extraction"""

    def __init__(self, api_key: str = None):
        if api_key is None:
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError("ANTHROPIC_API_KEY environment variable not set")

        self.client = Anthropic(api_key=api_key)
        self.model = "claude-3-5-sonnet-20241022"

    def chat(self, messages: List[Dict[str, str]], system_prompt: str = None) -> str:
        """Send a chat message and get a response"""
        kwargs = {
            "model": self.model,
            "max_tokens": 1024,
            "messages": messages,
        }

        if system_prompt:
            kwargs["system"] = system_prompt

        response = self.client.messages.create(**kwargs)

        return response.content[0].text

    def extract_phrases(self, conversation_text: str) -> List[Dict[str, str]]:
        """Extract meaningful phrases from conversation text"""
        system_prompt = """あなたは音読学習の支援者です。
会話から、ユーザが音読した重要なフレーズを抽出してください。

以下の基準でフレーズを選んでください：
- ユーザが実際に音読したフレーズ
- 印象的な表現や覚えておきたい言い回し
- 文学的に価値のある一節

各フレーズについて、以下の形式でJSON配列を返してください：
[
  {
    "phrase": "抽出したフレーズ",
    "context": "そのフレーズが出てきた会話の文脈（前後の文）"
  }
]

フレーズが見つからない場合は空の配列 [] を返してください。
JSONのみを返し、他の説明は不要です。"""

        messages = [
            {
                "role": "user",
                "content": f"以下の会話からフレーズを抽出してください：\n\n{conversation_text}"
            }
        ]

        response_text = self.chat(messages, system_prompt=system_prompt)

        # Parse JSON response
        import json
        try:
            # Remove markdown code blocks if present
            response_text = response_text.strip()
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            response_text = response_text.strip()

            phrases = json.loads(response_text)
            return phrases if isinstance(phrases, list) else []
        except json.JSONDecodeError:
            # If parsing fails, return empty list
            return []
