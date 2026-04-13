import sqlite3
import json
import time
import hashlib
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import os

class MemoryDatabase:
    def __init__(self, db_path: str = None):
        self.db_path = db_path or os.path.join(os.path.dirname(__file__), '../data/memory.db')
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.init_database()

    def init_database(self):
        """Initialize the SQLite database with required tables"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    metadata TEXT,
                    timestamp REAL NOT NULL,
                    session_id TEXT,
                    message_type TEXT,
                    importance_score REAL DEFAULT 0.5,
                    tags TEXT,
                    is_private BOOLEAN DEFAULT 0,
                    embedding BLOB
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS memory_summaries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    summary_text TEXT NOT NULL,
                    memory_ids TEXT,
                    timestamp REAL NOT NULL,
                    compression_ratio REAL
                )
            """)

            # Create indexes for better search performance
            conn.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON memories(timestamp)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_session ON memories(session_id)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_importance ON memories(importance_score)")

            # Enable FTS5 for full-text search
            conn.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts USING fts5(
                    content, session_id, message_type, content='memories', content_rowid='rowid'
                )
            """)

    def add_memory(self, content: str, session_id: str, message_type: str,
                   metadata: dict = None, importance_score: float = 0.5,
                   tags: List[str] = None, is_private: bool = False) -> int:
        """Add a new memory to the database"""
        timestamp = time.time()
        metadata_json = json.dumps(metadata or {})
        tags_json = json.dumps(tags or [])

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                INSERT INTO memories (content, metadata, timestamp, session_id,
                                    message_type, importance_score, tags, is_private)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (content, metadata_json, timestamp, session_id, message_type,
                 importance_score, tags_json, is_private))

            memory_id = cursor.lastrowid

            # Add to FTS index
            conn.execute("""
                INSERT INTO memories_fts (rowid, content, session_id, message_type)
                VALUES (?, ?, ?, ?)
            """, (memory_id, content, session_id, message_type))

            return memory_id

    def search_memories(self, query: str, limit: int = 10,
                       min_importance: float = 0.0) -> List[Dict]:
        """Search memories using FTS5 full-text search"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("""
                SELECT m.*, fts.rank
                FROM memories_fts fts
                JOIN memories m ON fts.rowid = m.id
                WHERE fts.content MATCH ? AND m.importance_score >= ?
                ORDER BY fts.rank, m.importance_score DESC
                LIMIT ?
            """, (query, min_importance, limit))

            results = []
            for row in cursor.fetchall():
                memory = dict(row)
                memory['metadata'] = json.loads(memory['metadata'])
                memory['tags'] = json.loads(memory['tags'])
                memory['timestamp'] = datetime.fromtimestamp(memory['timestamp'])
                results.append(memory)

            return results

    def get_recent_memories(self, limit: int = 20,
                           since_days: int = 7) -> List[Dict]:
        """Get recent memories from the specified time period"""
        cutoff_time = time.time() - (since_days * 24 * 3600)

        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("""
                SELECT * FROM memories
                WHERE timestamp >= ? AND is_private = 0
                ORDER BY timestamp DESC
                LIMIT ?
            """, (cutoff_time, limit))

            results = []
            for row in cursor.fetchall():
                memory = dict(row)
                memory['metadata'] = json.loads(memory['metadata'])
                memory['tags'] = json.loads(memory['tags'])
                memory['timestamp'] = datetime.fromtimestamp(memory['timestamp'])
                results.append(memory)

            return results

    def add_summary(self, summary_text: str, memory_ids: List[int],
                   compression_ratio: float = 1.0) -> int:
        """Add a memory summary"""
        timestamp = time.time()
        memory_ids_json = json.dumps(memory_ids)

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                INSERT INTO memory_summaries (summary_text, memory_ids, timestamp, compression_ratio)
                VALUES (?, ?, ?, ?)
            """, (summary_text, memory_ids_json, timestamp, compression_ratio))

            return cursor.lastrowid

    def cleanup_old_memories(self, retention_days: int = 30):
        """Remove memories older than the retention period"""
        cutoff_time = time.time() - (retention_days * 24 * 3600)

        with sqlite3.connect(self.db_path) as conn:
            # Delete from FTS index first
            cursor = conn.execute("""
                DELETE FROM memories_fts
                WHERE rowid IN (
                    SELECT id FROM memories
                    WHERE timestamp < ?
                )
            """, (cutoff_time,))

            # Delete from main table
            cursor = conn.execute("""
                DELETE FROM memories
                WHERE timestamp < ?
            """, (cutoff_time,))

            return cursor.rowcount

    def get_statistics(self) -> Dict:
        """Get memory database statistics"""
        with sqlite3.connect(self.db_path) as conn:
            # Total memories
            cursor = conn.execute("SELECT COUNT(*) FROM memories")
            total_memories = cursor.fetchone()[0]

            # Private memories
            cursor = conn.execute("SELECT COUNT(*) FROM memories WHERE is_private = 1")
            private_memories = cursor.fetchone()[0]

            # Memories by type
            cursor = conn.execute("""
                SELECT message_type, COUNT(*)
                FROM memories
                GROUP BY message_type
            """)
            memories_by_type = dict(cursor.fetchall())

            # Database size
            db_size = os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0

            return {
                'total_memories': total_memories,
                'private_memories': private_memories,
                'memories_by_type': memories_by_type,
                'database_size_bytes': db_size,
                'last_updated': datetime.now().isoformat()
            }