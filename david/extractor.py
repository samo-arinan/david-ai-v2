"""Automatic phrase extraction from conversations"""

from typing import List, Dict
from .llm import LLM
from .storage import Storage


class PhraseExtractor:
    """Extracts phrases from ongoing conversations"""

    def __init__(self, llm: LLM, storage: Storage, extraction_threshold: int = 5):
        self.llm = llm
        self.storage = storage
        self.extraction_threshold = extraction_threshold  # Number of messages before extraction
        self.conversation_buffer = []
        self.message_count = 0

    def add_message(self, role: str, content: str):
        """Add a message to the conversation buffer"""
        self.conversation_buffer.append({"role": role, "content": content})
        self.message_count += 1

    def should_extract(self) -> bool:
        """Check if it's time to extract phrases"""
        return self.message_count >= self.extraction_threshold

    def extract_and_save(self, session_id: str) -> List[Dict]:
        """Extract phrases from the current buffer and save them"""
        if not self.conversation_buffer:
            return []

        # Build conversation text
        conversation_text = "\n".join([
            f"{msg['role']}: {msg['content']}"
            for msg in self.conversation_buffer
        ])

        # Extract phrases using LLM
        extracted = self.llm.extract_phrases(conversation_text)

        # Save each phrase
        saved_phrases = []
        for item in extracted:
            phrase = item.get("phrase", "")
            context = item.get("context", "")

            if phrase:  # Only save non-empty phrases
                phrase_data = self.storage.save_phrase(
                    phrase=phrase,
                    context=context,
                    session_id=session_id,
                    tags=["auto-extracted"]
                )
                saved_phrases.append(phrase_data)

        # Reset counter but keep some context
        self.message_count = 0
        # Keep last 2 messages for context continuity
        self.conversation_buffer = self.conversation_buffer[-2:]

        return saved_phrases

    def clear_buffer(self):
        """Clear the conversation buffer"""
        self.conversation_buffer = []
        self.message_count = 0
