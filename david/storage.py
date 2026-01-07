"""Data storage and retrieval"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
import uuid


class Storage:
    """Manages persistent storage of phrases and sessions"""

    def __init__(self, data_dir: Optional[str] = None):
        if data_dir is None:
            data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.phrases_file = self.data_dir / "phrases.json"
        self.sessions_file = self.data_dir / "sessions.json"

        self._ensure_files_exist()

    def _ensure_files_exist(self):
        """Create data files if they don't exist"""
        if not self.phrases_file.exists():
            self.phrases_file.write_text(json.dumps([], indent=2))

        if not self.sessions_file.exists():
            self.sessions_file.write_text(json.dumps([], indent=2))

    def save_phrase(self, phrase: str, context: str, session_id: str, tags: Optional[List[str]] = None) -> Dict:
        """Save a phrase with context"""
        phrases = self._load_phrases()

        phrase_data = {
            "id": str(uuid.uuid4()),
            "phrase": phrase,
            "context": context,
            "timestamp": datetime.now().isoformat(),
            "tags": tags or ["auto-extracted"],
            "session_id": session_id
        }

        phrases.append(phrase_data)
        self._save_phrases(phrases)

        return phrase_data

    def get_phrases(self, session_id: Optional[str] = None, limit: Optional[int] = None) -> List[Dict]:
        """Get phrases, optionally filtered by session"""
        phrases = self._load_phrases()

        if session_id:
            phrases = [p for p in phrases if p.get("session_id") == session_id]

        # Sort by timestamp, most recent first
        phrases.sort(key=lambda p: p.get("timestamp", ""), reverse=True)

        if limit:
            phrases = phrases[:limit]

        return phrases

    def search_phrases(self, query: str, limit: int = 10) -> List[Dict]:
        """Search phrases by keyword (simple substring match)"""
        phrases = self._load_phrases()
        query_lower = query.lower()

        # Find phrases that contain the query
        matches = []
        for phrase in phrases:
            if query_lower in phrase.get("phrase", "").lower() or query_lower in phrase.get("context", "").lower():
                matches.append(phrase)

        # Sort by timestamp, most recent first
        matches.sort(key=lambda p: p.get("timestamp", ""), reverse=True)

        return matches[:limit]

    def create_session(self) -> str:
        """Create a new session and return its ID"""
        sessions = self._load_sessions()

        session_id = str(uuid.uuid4())
        session_data = {
            "session_id": session_id,
            "start_time": datetime.now().isoformat(),
            "end_time": None,
            "phrase_count": 0
        }

        sessions.append(session_data)
        self._save_sessions(sessions)

        return session_id

    def end_session(self, session_id: str):
        """Mark a session as ended and update phrase count"""
        sessions = self._load_sessions()
        phrases = self._load_phrases()

        for session in sessions:
            if session.get("session_id") == session_id:
                session["end_time"] = datetime.now().isoformat()
                session["phrase_count"] = len([p for p in phrases if p.get("session_id") == session_id])
                break

        self._save_sessions(sessions)

    def get_sessions(self, limit: Optional[int] = None) -> List[Dict]:
        """Get all sessions, most recent first"""
        sessions = self._load_sessions()
        sessions.sort(key=lambda s: s.get("start_time", ""), reverse=True)

        if limit:
            sessions = sessions[:limit]

        return sessions

    def get_session(self, session_id: str) -> Optional[Dict]:
        """Get a specific session by ID"""
        sessions = self._load_sessions()

        for session in sessions:
            if session.get("session_id") == session_id:
                return session

        return None

    def _load_phrases(self) -> List[Dict]:
        """Load phrases from file"""
        try:
            return json.loads(self.phrases_file.read_text())
        except Exception:
            return []

    def _save_phrases(self, phrases: List[Dict]):
        """Save phrases to file"""
        self.phrases_file.write_text(json.dumps(phrases, indent=2, ensure_ascii=False))

    def _load_sessions(self) -> List[Dict]:
        """Load sessions from file"""
        try:
            return json.loads(self.sessions_file.read_text())
        except Exception:
            return []

    def _save_sessions(self, sessions: List[Dict]):
        """Save sessions to file"""
        self.sessions_file.write_text(json.dumps(sessions, indent=2, ensure_ascii=False))
