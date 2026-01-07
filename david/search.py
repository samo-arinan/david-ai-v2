"""Search functionality for phrases"""

from typing import List, Dict
from .storage import Storage


class PhraseSearch:
    """Search and retrieve phrases"""

    def __init__(self, storage: Storage):
        self.storage = storage

    def search(self, query: str, limit: int = 10) -> List[Dict]:
        """Search for phrases by keyword"""
        return self.storage.search_phrases(query, limit=limit)

    def recent(self, limit: int = 10) -> List[Dict]:
        """Get recent phrases"""
        return self.storage.get_phrases(limit=limit)

    def by_session(self, session_id: str) -> List[Dict]:
        """Get all phrases from a specific session"""
        return self.storage.get_phrases(session_id=session_id)

    def format_phrase(self, phrase_data: Dict) -> str:
        """Format a phrase for display"""
        phrase = phrase_data.get("phrase", "")
        context = phrase_data.get("context", "")
        timestamp = phrase_data.get("timestamp", "")[:19]  # Remove milliseconds
        phrase_id = phrase_data.get("id", "")[:8]  # Short ID

        output = f"\n[{phrase_id}] {timestamp}\n"
        output += f"フレーズ: {phrase}\n"
        if context:
            output += f"文脈: {context}\n"

        return output

    def format_phrases(self, phrases: List[Dict]) -> str:
        """Format multiple phrases for display"""
        if not phrases:
            return "フレーズが見つかりませんでした。"

        output = f"\n{len(phrases)}件のフレーズが見つかりました：\n"
        output += "=" * 50

        for phrase_data in phrases:
            output += self.format_phrase(phrase_data)
            output += "-" * 50

        return output
