import re
import math
from typing import List, Dict, Optional
from .memory_db import MemoryDatabase

class SemanticSearch:
    def __init__(self):
        self.db = MemoryDatabase()

    def search(self, query: str, limit: int = 10) -> List[Dict]:
        """Perform semantic search on memories"""
        # For now, implement a simplified semantic search
        # In a production version, this would use embeddings and vector similarity

        # Get all recent memories for semantic analysis
        recent_memories = self.db.get_recent_memories(limit=100)

        # Calculate semantic similarity scores
        scored_memories = []
        query_terms = self._extract_terms(query.lower())

        for memory in recent_memories:
            similarity = self._calculate_semantic_similarity(
                query_terms, memory['content'].lower()
            )

            if similarity > 0.1:  # Minimum threshold
                memory['similarity'] = similarity
                scored_memories.append(memory)

        # Sort by similarity score
        scored_memories.sort(key=lambda x: x['similarity'], reverse=True)

        return scored_memories[:limit]

    def _extract_terms(self, text: str) -> List[str]:
        """Extract meaningful terms from text"""
        # Remove common stop words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have',
            'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should'
        }

        # Extract words (alphanumeric and some special characters)
        words = re.findall(r'\b[a-zA-Z0-9_\-]+\b', text)

        # Filter stop words and short words
        meaningful_terms = [
            word for word in words
            if word.lower() not in stop_words and len(word) > 2
        ]

        return meaningful_terms

    def _calculate_semantic_similarity(self, query_terms: List[str],
                                      content: str) -> float:
        """Calculate semantic similarity between query and content"""
        content_terms = self._extract_terms(content)

        if not query_terms or not content_terms:
            return 0.0

        # Term frequency in content
        content_tf = {}
        for term in content_terms:
            content_tf[term] = content_tf.get(term, 0) + 1

        # Calculate TF-IDF like score
        similarity_score = 0.0
        total_query_terms = len(query_terms)

        for query_term in query_terms:
            # Direct term match
            if query_term in content_tf:
                tf_score = content_tf[query_term] / len(content_terms)
                similarity_score += tf_score

            # Semantic similarity (simplified)
            semantic_matches = self._find_semantic_matches(query_term, content_terms)
            for match_term, match_score in semantic_matches:
                tf_score = content_tf.get(match_term, 0) / len(content_terms)
                similarity_score += tf_score * match_score * 0.5  # Reduced weight

        # Normalize by query length
        if total_query_terms > 0:
            similarity_score /= total_query_terms

        return min(similarity_score, 1.0)

    def _find_semantic_matches(self, query_term: str, content_terms: List[str]) -> List[tuple]:
        """Find semantically related terms (simplified implementation)"""
        matches = []

        # Define semantic relationships (in production, this would use word embeddings)
        semantic_groups = {
            'code': ['program', 'script', 'function', 'class', 'method', 'algorithm'],
            'error': ['bug', 'issue', 'problem', 'exception', 'fail', 'crash'],
            'fix': ['solve', 'resolve', 'repair', 'correct', 'patch'],
            'create': ['build', 'make', 'develop', 'implement', 'write'],
            'test': ['check', 'verify', 'validate', 'debug', 'experiment'],
            'document': ['doc', 'readme', 'comment', 'explain', 'describe'],
            'database': ['db', 'sql', 'query', 'table', 'record', 'data'],
            'api': ['endpoint', 'service', 'interface', 'rest', 'graphql'],
            'ui': ['interface', 'frontend', 'display', 'layout', 'design'],
            'config': ['setting', 'option', 'parameter', 'environment', 'setup']
        }

        # Find direct semantic matches
        for group_terms in semantic_groups.values():
            if query_term in group_terms:
                for term in group_terms:
                    if term in content_terms and term != query_term:
                        matches.append((term, 0.7))  # High semantic similarity

        # Find partial matches (substring)
        for content_term in content_terms:
            if (query_term in content_term or content_term in query_term) and query_term != content_term:
                matches.append((content_term, 0.4))  # Medium similarity

        # Find similar length words (very basic similarity)
        query_len = len(query_term)
        for content_term in content_terms:
            if (abs(len(content_term) - query_len) <= 2 and
                content_term != query_term and
                not any(vowel in content_term for vowel in 'aeiou') ==
                any(vowel in query_term for vowel in 'aeiou')):
                matches.append((content_term, 0.2))  # Low similarity

        return matches

    def get_related_memories(self, memory_id: int, limit: int = 5) -> List[Dict]:
        """Find memories related to a specific memory"""
        # Get the target memory
        with sqlite3.connect(self.db.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM memories WHERE id = ?", (memory_id,))
            target_memory = cursor.fetchone()

        if not target_memory:
            return []

        target_memory = dict(target_memory)
        target_terms = self._extract_terms(target_memory['content'].lower())

        # Find related memories from the same session or recent ones
        recent_memories = self.db.get_recent_memories(limit=50)

        related_memories = []
        for memory in recent_memories:
            if memory['id'] == memory_id:
                continue

            similarity = self._calculate_semantic_similarity(
                target_terms, memory['content'].lower()
            )

            if similarity > 0.15:  # Threshold for relatedness
                memory['relatedness_score'] = similarity
                related_memories.append(memory)

        # Sort by relatedness
        related_memories.sort(key=lambda x: x['relatedness_score'], reverse=True)

        return related_memories[:limit]