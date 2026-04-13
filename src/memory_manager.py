import re
import time
from typing import List, Dict, Optional
from datetime import datetime
from .memory_db import MemoryDatabase
from .semantic_search import SemanticSearch

class MemoryManager:
    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.db = MemoryDatabase()
        self.semantic_search = SemanticSearch()
        self.session_id = None
        self.private_tag = self.config.get('private_tag', '<private>')

    def start_session(self, session_id: str):
        """Start a new memory session"""
        self.session_id = session_id

    def process_user_message(self, content: str, metadata: Dict = None) -> Dict:
        """Process and store user message"""
        if not self.session_id:
            return {'status': 'error', 'message': 'No active session'}

        # Check for private content
        is_private = self.private_tag in content
        if is_private:
            content = content.replace(self.private_tag, '').strip()

        # Calculate importance score
        importance = self._calculate_importance(content, 'user')

        # Extract tags
        tags = self._extract_tags(content)

        # Store memory
        memory_id = self.db.add_memory(
            content=content,
            session_id=self.session_id,
            message_type='user',
            metadata=metadata,
            importance_score=importance,
            tags=tags,
            is_private=is_private
        )

        return {
            'status': 'success',
            'memory_id': memory_id,
            'is_private': is_private,
            'importance': importance
        }

    def process_assistant_message(self, content: str, metadata: Dict = None) -> Dict:
        """Process and store assistant message"""
        if not self.session_id:
            return {'status': 'error', 'message': 'No active session'}

        # Calculate importance score
        importance = self._calculate_importance(content, 'assistant')

        # Extract tags
        tags = self._extract_tags(content)

        # Store memory
        memory_id = self.db.add_memory(
            content=content,
            session_id=self.session_id,
            message_type='assistant',
            metadata=metadata,
            importance_score=importance,
            tags=tags,
            is_private=False
        )

        return {
            'status': 'success',
            'memory_id': memory_id,
            'importance': importance
        }

    def search_memories(self, query: str, limit: int = 10) -> List[Dict]:
        """Search memories using both keyword and semantic search"""
        # Combine traditional FTS with semantic search
        keyword_results = self.db.search_memories(query, limit=limit)
        semantic_results = self.semantic_search.search(query, limit=limit)

        # Merge and deduplicate results
        merged_results = self._merge_search_results(keyword_results, semantic_results)

        return merged_results[:limit]

    def get_context_for_query(self, query: str, max_tokens: int = 1000) -> str:
        """Get relevant context for a query within token limit"""
        memories = self.search_memories(query, limit=20)

        context_parts = []
        current_tokens = 0

        for memory in memories:
            memory_text = f"[{memory['message_type']}] {memory['content']}"
            memory_tokens = len(memory_text.split())

            if current_tokens + memory_tokens <= max_tokens:
                context_parts.append(memory_text)
                current_tokens += memory_tokens
            else:
                break

        return "\n".join(context_parts)

    def _calculate_importance(self, content: str, message_type: str) -> float:
        """Calculate importance score for a message"""
        score = 0.5  # Base score

        # Length factor
        if len(content) > 500:
            score += 0.2
        elif len(content) > 200:
            score += 0.1

        # Keyword factors
        important_keywords = [
            'important', 'critical', 'urgent', 'remember', 'key', 'main',
            'essential', 'vital', 'crucial', 'significant'
        ]

        content_lower = content.lower()
        for keyword in important_keywords:
            if keyword in content_lower:
                score += 0.1

        # Code blocks
        if '```' in content:
            score += 0.15

        # Questions
        if '?' in content and message_type == 'user':
            score += 0.1

        # Commands/directives
        if any(cmd in content_lower for cmd in ['create', 'build', 'implement', 'develop']):
            score += 0.15

        return min(score, 1.0)

    def _extract_tags(self, content: str) -> List[str]:
        """Extract tags from content"""
        tags = []

        # Extract hashtags
        hashtags = re.findall(r'#(\w+)', content)
        tags.extend(hashtags)

        # Extract code languages
        code_matches = re.findall(r'```(\w+)', content)
        tags.extend([f'code-{lang}' for lang in code_matches])

        # Extract project references
        project_patterns = [
            r'project[:\s]+([\w\-]+)',
            r'repo[:\s]+([\w\-]+)',
            r'file[:\s]+([\w\-/\.]+)'
        ]

        for pattern in project_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            tags.extend([f'ref-{match}' for match in matches])

        return list(set(tags))  # Remove duplicates

    def _merge_search_results(self, keyword_results: List[Dict],
                             semantic_results: List[Dict]) -> List[Dict]:
        """Merge and rank search results from different methods"""
        # Create a combined ranking
        combined_scores = {}

        # Add keyword results with base score
        for result in keyword_results:
            memory_id = result['id']
            combined_scores[memory_id] = {
                'data': result,
                'score': result.get('rank', 0.5) * 0.6  # Weight keyword search
            }

        # Add semantic results with adjusted score
        for result in semantic_results:
            memory_id = result['id']
            semantic_score = result.get('similarity', 0.5)

            if memory_id in combined_scores:
                # Boost existing result
                combined_scores[memory_id]['score'] += semantic_score * 0.4
            else:
                # Add new result
                combined_scores[memory_id] = {
                    'data': result,
                    'score': semantic_score * 0.4
                }

        # Sort by combined score
        sorted_results = sorted(
            combined_scores.values(),
            key=lambda x: x['score'],
            reverse=True
        )

        return [item['data'] for item in sorted_results]

    def cleanup_old_memories(self):
        """Clean up old memories based on retention policy"""
        retention_days = self.config.get('retention_days', 30)
        removed_count = self.db.cleanup_old_memories(retention_days)
        return removed_count

    def get_statistics(self) -> Dict:
        """Get memory system statistics"""
        return self.db.get_statistics()