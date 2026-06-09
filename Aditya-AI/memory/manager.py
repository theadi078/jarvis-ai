"""
============================================================
Aditya AI — Memory Manager
Persistent memory: conversations, preferences,
custom commands, frequently used paths.
Uses SQLite for storage.
============================================================
"""

import json
from pathlib import Path
from datetime import datetime
from loguru import logger

import config


class MemoryManager:
    """
    Handles all persistent memory for Aditya AI.
    - Conversation history (SQLite)
    - User preferences (JSON)
    - Custom commands (JSON)
    - Frequently accessed paths
    """

    def __init__(self):
        self._db = None
        self._preferences: dict = {}
        self._custom_commands: dict = {}
        self._session_history: list = []

        self._init_database()
        self._load_preferences()
        self._load_custom_commands()

    # ── Database ──────────────────────────────────────────────

    def _init_database(self):
        """Initialize SQLite database."""
        try:
            from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float
            from sqlalchemy.orm import DeclarativeBase, sessionmaker

            class Base(DeclarativeBase):
                pass

            class Interaction(Base):
                __tablename__ = "interactions"
                id = Column(Integer, primary_key=True)
                user_input = Column(Text)
                assistant_response = Column(Text)
                timestamp = Column(DateTime, default=datetime.now)
                category = Column(String(50), default="general")

            class Memory(Base):
                __tablename__ = "memory"
                id = Column(Integer, primary_key=True)
                key = Column(String(200), unique=True)
                value = Column(Text)
                category = Column(String(50))
                updated_at = Column(DateTime, default=datetime.now)
                access_count = Column(Integer, default=0)

            engine = create_engine(f"sqlite:///{config.MEMORY_DB_PATH}")
            Base.metadata.create_all(engine)
            self._Session = sessionmaker(bind=engine)
            self._Interaction = Interaction
            self._Memory = Memory
            self._engine = engine
            logger.info(f"Memory database initialized: {config.MEMORY_DB_PATH}")
        except Exception as e:
            logger.error(f"Database init error: {e}")
            self._Session = None

    # ── Conversation History ──────────────────────────────────

    def add_interaction(self, user_input: str, response: str, category: str = "general"):
        """Save an interaction to persistent storage."""
        self._session_history.append({
            "user": user_input,
            "assistant": response,
            "timestamp": datetime.now().isoformat(),
        })

        if not self._Session:
            return

        try:
            session = self._Session()
            interaction = self._Interaction(
                user_input=user_input,
                assistant_response=response,
                category=category,
                timestamp=datetime.now(),
            )
            session.add(interaction)
            session.commit()
            session.close()
        except Exception as e:
            logger.error(f"Save interaction error: {e}")

    def get_recent_interactions(self, limit: int = 20) -> list[dict]:
        """Get recent conversation history."""
        if not self._Session:
            return self._session_history[-limit:]

        try:
            session = self._Session()
            rows = (
                session.query(self._Interaction)
                .order_by(self._Interaction.timestamp.desc())
                .limit(limit)
                .all()
            )
            session.close()
            return [
                {
                    "user": r.user_input,
                    "assistant": r.assistant_response,
                    "timestamp": r.timestamp.isoformat() if r.timestamp else "",
                }
                for r in reversed(rows)
            ]
        except Exception as e:
            logger.error(f"Get interactions error: {e}")
            return []

    def get_interaction_count(self) -> int:
        """Get total number of stored interactions."""
        if not self._Session:
            return len(self._session_history)
        try:
            session = self._Session()
            count = session.query(self._Interaction).count()
            session.close()
            return count
        except Exception:
            return 0

    def clear_session(self):
        """Clear current session history (not database)."""
        self._session_history.clear()

    # ── Key-Value Memory ──────────────────────────────────────

    def remember(self, key: str, value: str, category: str = "general"):
        """Store a key-value memory item."""
        if not self._Session:
            return

        try:
            session = self._Session()
            existing = session.query(self._Memory).filter_by(key=key).first()
            if existing:
                existing.value = value
                existing.updated_at = datetime.now()
                existing.access_count += 1
            else:
                mem = self._Memory(
                    key=key,
                    value=value,
                    category=category,
                )
                session.add(mem)
            session.commit()
            session.close()
            logger.info(f"Remembered: {key} = {value[:50]}")
        except Exception as e:
            logger.error(f"Remember error: {e}")

    def recall(self, key: str) -> str | None:
        """Retrieve a remembered value by key."""
        if not self._Session:
            return None
        try:
            session = self._Session()
            mem = session.query(self._Memory).filter_by(key=key).first()
            session.close()
            return mem.value if mem else None
        except Exception as e:
            logger.error(f"Recall error: {e}")
            return None

    def get_all_memories(self, category: str = None) -> list[dict]:
        """Get all stored memories."""
        if not self._Session:
            return []
        try:
            session = self._Session()
            query = session.query(self._Memory)
            if category:
                query = query.filter_by(category=category)
            rows = query.order_by(self._Memory.access_count.desc()).all()
            session.close()
            return [{"key": r.key, "value": r.value, "category": r.category} for r in rows]
        except Exception as e:
            logger.error(f"Get memories error: {e}")
            return []

    # ── Preferences ───────────────────────────────────────────

    def _load_preferences(self):
        """Load user preferences from JSON file."""
        try:
            if config.PREFERENCES_PATH.exists():
                self._preferences = json.loads(config.PREFERENCES_PATH.read_text())
            else:
                self._preferences = {
                    "theme": config.THEME,
                    "voice_rate": config.VOICE_RATE,
                    "ai_provider": config.DEFAULT_AI_PROVIDER,
                    "always_listening": config.ALWAYS_LISTENING,
                    "startup_greeting": True,
                    "notifications": True,
                }
                self._save_preferences()
        except Exception as e:
            logger.error(f"Load preferences error: {e}")
            self._preferences = {}

    def _save_preferences(self):
        """Save preferences to disk."""
        try:
            config.PREFERENCES_PATH.write_text(
                json.dumps(self._preferences, indent=2)
            )
        except Exception as e:
            logger.error(f"Save preferences error: {e}")

    def get_preference(self, key: str, default=None):
        return self._preferences.get(key, default)

    def set_preference(self, key: str, value):
        self._preferences[key] = value
        self._save_preferences()
        logger.info(f"Preference updated: {key} = {value}")

    def get_all_preferences(self) -> dict:
        return dict(self._preferences)

    # ── Custom Commands ───────────────────────────────────────

    def _load_custom_commands(self):
        """Load custom voice commands."""
        try:
            if config.CUSTOM_COMMANDS_PATH.exists():
                self._custom_commands = json.loads(
                    config.CUSTOM_COMMANDS_PATH.read_text()
                )
        except Exception as e:
            logger.error(f"Load custom commands error: {e}")
            self._custom_commands = {}

    def add_custom_command(self, trigger: str, action: str) -> bool:
        """Add a custom voice command."""
        self._custom_commands[trigger.lower()] = action
        try:
            config.CUSTOM_COMMANDS_PATH.write_text(
                json.dumps(self._custom_commands, indent=2)
            )
            logger.info(f"Custom command added: '{trigger}' → '{action}'")
            return True
        except Exception as e:
            logger.error(f"Save custom command error: {e}")
            return False

    def get_custom_command(self, trigger: str) -> str | None:
        return self._custom_commands.get(trigger.lower())

    def get_all_custom_commands(self) -> dict:
        return dict(self._custom_commands)

    # ── Save / Load All ───────────────────────────────────────

    def save(self):
        """Save all memory to disk."""
        self._save_preferences()
        logger.info("Memory saved.")

    def get_stats(self) -> dict:
        """Get memory statistics."""
        return {
            "total_interactions": self.get_interaction_count(),
            "session_messages": len(self._session_history),
            "custom_commands": len(self._custom_commands),
            "preferences": len(self._preferences),
            "memories": len(self.get_all_memories()),
        }
