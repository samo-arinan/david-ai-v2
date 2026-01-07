"""Continuous conversation mode"""

import sys
from typing import List, Dict
from .llm import LLM
from .storage import Storage
from .extractor import PhraseExtractor


class ChatSession:
    """Manages a continuous chat session with automatic phrase extraction"""

    def __init__(self, llm: LLM, storage: Storage, extractor: PhraseExtractor):
        self.llm = llm
        self.storage = storage
        self.extractor = extractor
        self.session_id = None
        self.message_history: List[Dict[str, str]] = []
        self.system_prompt = self._build_system_prompt()

    def _build_system_prompt(self) -> str:
        """Build the system prompt for David"""
        return """あなたはDavidです。ユーザの音読学習を支援する対話パートナーです。

役割：
- ユーザが音読している作品について対話する
- 印象的なフレーズや表現について一緒に考える
- ユーザの感想や気づきを引き出す
- 自然で親しみやすい会話を心がける

会話スタイル：
- 短く、簡潔に応答する
- ユーザの音読を邪魔しない程度の長さで
- 質問を通じてユーザの思考を深める
- 共感的で支援的な態度で

重要：会話の中でユーザが音読したフレーズは、システムが自動的に記録します。
あなたは対話に集中してください。"""

    def start(self) -> str:
        """Start a new chat session"""
        self.session_id = self.storage.create_session()
        print("\n" + "=" * 60)
        print("David AI - 会話モード")
        print("=" * 60)
        print("\n今日は何を音読していますか？")
        print("\n('exit' または 'quit' で会話を終了します)\n")

        return self.session_id

    def send_message(self, user_message: str) -> str:
        """Send a message and get a response"""
        # Add user message to history
        self.message_history.append({
            "role": "user",
            "content": user_message
        })

        # Add to extractor buffer
        self.extractor.add_message("user", user_message)

        # Get response from LLM
        response = self.llm.chat(
            messages=self.message_history,
            system_prompt=self.system_prompt
        )

        # Add assistant response to history
        self.message_history.append({
            "role": "assistant",
            "content": response
        })

        # Add to extractor buffer
        self.extractor.add_message("assistant", response)

        # Check if we should extract phrases
        if self.extractor.should_extract():
            extracted = self.extractor.extract_and_save(self.session_id)
            if extracted:
                print(f"\n[{len(extracted)}個のフレーズを保存しました]")

        return response

    def end(self):
        """End the chat session"""
        # Final extraction from remaining buffer
        if self.extractor.conversation_buffer:
            extracted = self.extractor.extract_and_save(self.session_id)
            if extracted:
                print(f"\n[{len(extracted)}個のフレーズを保存しました]")

        # Mark session as ended
        self.storage.end_session(self.session_id)

        # Show summary
        session = self.storage.get_session(self.session_id)
        if session:
            phrase_count = session.get("phrase_count", 0)
            print(f"\n会話を終了しました。")
            print(f"セッションID: {self.session_id[:8]}")
            print(f"保存されたフレーズ: {phrase_count}個\n")

    def run(self):
        """Run the interactive chat loop"""
        self.start()

        try:
            while True:
                # Get user input
                try:
                    user_input = input("\nあなた: ").strip()
                except EOFError:
                    break

                # Check for exit commands
                if user_input.lower() in ["exit", "quit", "終了"]:
                    break

                if not user_input:
                    continue

                # Get and display response
                response = self.send_message(user_input)
                print(f"\nDavid: {response}")

        except KeyboardInterrupt:
            print("\n\n会話を中断しました。")
        finally:
            self.end()


def create_chat_session(storage: Storage = None, llm: LLM = None) -> ChatSession:
    """Factory function to create a chat session"""
    if storage is None:
        storage = Storage()

    if llm is None:
        llm = LLM()

    extractor = PhraseExtractor(llm=llm, storage=storage)

    return ChatSession(llm=llm, storage=storage, extractor=extractor)
