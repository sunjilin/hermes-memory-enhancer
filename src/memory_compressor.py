import re
import json
from typing import List, Dict, Optional
from datetime import datetime
from .memory_db import MemoryDatabase

class MemoryCompressor:
    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.db = MemoryDatabase()
        self.compression_threshold = self.config.get('compression_threshold', 0.8)

    def compress_conversation(self, memories: List[Dict]) -> Dict:
        """Compress a conversation into a summary"""
        if not memories:
            return {'summary': '', 'compression_ratio': 1.0, 'original_count': 0}

        # Group memories by topic/session
        grouped_memories = self._group_memories_by_topic(memories)

        summaries = []
        total_original_tokens = 0
        total_summary_tokens = 0

        for topic, topic_memories in grouped_memories.items():
            topic_summary = self._summarize_topic(topic_memories)
            summaries.append(topic_summary)

            # Calculate token counts (simplified)
            original_text = ' '.join([m['content'] for m in topic_memories])
            total_original_tokens += len(original_text.split())
            total_summary_tokens += len(topic_summary['summary'].split())

        # Combine summaries
        combined_summary = self._combine_summaries(summaries)

        # Calculate overall compression ratio
        compression_ratio = (
            total_summary_tokens / total_original_tokens
            if total_original_tokens > 0 else 1.0
        )

        return {
            'summary': combined_summary,
            'compression_ratio': compression_ratio,
            'original_count': len(memories),
            'summary_count': len(summaries),
            'topics': list(grouped_memories.keys())
        }

    def _group_memories_by_topic(self, memories: List[Dict]) -> Dict[str, List[Dict]]:
        """Group memories by detected topics"""
        topics = {}

        # Topic detection keywords
        topic_keywords = {
            'code_development': ['code', 'function', 'class', 'implement', 'develop', 'build'],
            'debugging': ['error', 'bug', 'fix', 'issue', 'problem', 'debug'],
            'architecture': ['design', 'architecture', 'pattern', 'structure', 'system'],
            'database': ['database', 'sql', 'query', 'table', 'data', 'schema'],
            'api_design': ['api', 'endpoint', 'rest', 'service', 'interface'],
            'testing': ['test', 'unit test', 'integration', 'validate', 'verify'],
            'documentation': ['document', 'readme', 'comment', 'explain', 'guide'],
            'deployment': ['deploy', 'server', 'production', 'environment', 'docker']
        }

        for memory in memories:
            content_lower = memory['content'].lower()
            assigned_topics = []

            # Detect topics based on keywords
            for topic, keywords in topic_keywords.items():
                if any(keyword in content_lower for keyword in keywords):
                    assigned_topics.append(topic)

            # If no specific topic found, assign to 'general'
            if not assigned_topics:
                assigned_topics = ['general']

            # Add memory to all relevant topics
            for topic in assigned_topics:
                if topic not in topics:
                    topics[topic] = []
                topics[topic].append(memory)

        return topics

    def _summarize_topic(self, memories: List[Dict]) -> Dict:
        """Summarize memories within a specific topic"""
        if len(memories) == 1:
            return {
                'topic': self._detect_primary_topic(memories),
                'summary': memories[0]['content'][:500],  # Truncate long single memories
                'key_points': [memories[0]['content'][:100]],
                'memory_count': 1
            }

        # Extract key information
        key_points = self._extract_key_points(memories)
        main_actions = self._extract_actions(memories)
        important_decisions = self._extract_decisions(memories)

        # Generate summary
        summary_parts = []

        if main_actions:
            summary_parts.append(f"Main actions: {', '.join(main_actions)}")

        if important_decisions:
            summary_parts.append(f"Key decisions: {', '.join(important_decisions)}")

        if key_points:
            summary_parts.append(f"Important details: {'; '.join(key_points[:3])}")

        summary = ". ".join(summary_parts)

        return {
            'topic': self._detect_primary_topic(memories),
            'summary': summary,
            'key_points': key_points,
            'memory_count': len(memories),
            'actions': main_actions,
            'decisions': important_decisions
        }

    def _extract_key_points(self, memories: List[Dict]) -> List[str]:
        """Extract key points from memories"""
        key_points = []

        for memory in memories:
            content = memory['content']

            # Extract code snippets
            code_snippets = re.findall(r'```[\s\S]*?```', content)
            for snippet in code_snippets[:2]:  # Limit to 2 snippets per memory
                # Clean up code snippet for summary
                clean_snippet = re.sub(r'```\w*\n?', '', snippet).strip()
                if len(clean_snippet) > 50:
                    clean_snippet = clean_snippet[:100] + "..."
                key_points.append(f"Code: {clean_snippet}")

            # Extract important statements (sentences with key words)
            sentences = re.split(r'[.!?]+', content)
            for sentence in sentences:
                sentence = sentence.strip()
                if (len(sentence) > 20 and
                    any(keyword in sentence.lower() for keyword in
                        ['important', 'key', 'critical', 'must', 'should', 'need'])):
                    key_points.append(sentence[:100])

        return list(set(key_points))[:10]  # Remove duplicates and limit

    def _extract_actions(self, memories: List[Dict]) -> List[str]:
        """Extract action items from memories"""
        actions = []
        action_keywords = ['create', 'implement', 'build', 'develop', 'add', 'modify', 'fix', 'remove']

        for memory in memories:
            content_lower = memory['content'].lower()
            sentences = re.split(r'[.!?]+', memory['content'])

            for sentence in sentences:
                sentence_lower = sentence.lower().strip()
                if any(keyword in sentence_lower for keyword in action_keywords):
                    # Clean up the action sentence
                    clean_action = re.sub(r'\s+', ' ', sentence.strip())
                    if len(clean_action) > 10:
                        actions.append(clean_action[:80])

        return list(set(actions))[:5]

    def _extract_decisions(self, memories: List[Dict]) -> List[str]:
        """Extract decisions made in memories"""
        decisions = []
        decision_keywords = ['decided', 'choose', 'select', 'opt for', 'go with', 'will use']

        for memory in memories:
            content_lower = memory['content'].lower()
            sentences = re.split(r'[.!?]+', memory['content'])

            for sentence in sentences:
                sentence_lower = sentence.lower().strip()
                if any(keyword in sentence_lower for keyword in decision_keywords):
                    clean_decision = re.sub(r'\s+', ' ', sentence.strip())
                    if len(clean_decision) > 10:
                        decisions.append(clean_decision[:100])

        return list(set(decisions))[:3]

    def _detect_primary_topic(self, memories: List[Dict]) -> str:
        """Detect the primary topic of a group of memories"""
        # Count topic occurrences
        topic_counts = {}

        topic_keywords = {
            'code_development': ['code', 'function', 'class', 'implement'],
            'debugging': ['error', 'bug', 'fix', 'issue'],
            'architecture': ['design', 'architecture', 'pattern'],
            'database': ['database', 'sql', 'query', 'table'],
            'api_design': ['api', 'endpoint', 'rest'],
            'testing': ['test', 'unit test', 'integration'],
            'documentation': ['document', 'readme', 'comment'],
            'deployment': ['deploy', 'server', 'production']
        }

        for memory in memories:
            content_lower = memory['content'].lower()

            for topic, keywords in topic_keywords.items():
                for keyword in keywords:
                    if keyword in content_lower:
                        topic_counts[topic] = topic_counts.get(topic, 0) + 1

        # Return the most frequent topic
        if topic_counts:
            return max(topic_counts.items(), key=lambda x: x[1])[0]
        else:
            return 'general'

    def _combine_summaries(self, summaries: List[Dict]) -> str:
        """Combine multiple topic summaries into one"""
        if not summaries:
            return ""

        if len(summaries) == 1:
            return summaries[0]['summary']

        # Create a combined summary
        combined_parts = []

        for summary in summaries:
            topic = summary['topic'].replace('_', ' ').title()
            combined_parts.append(f"{topic}: {summary['summary']}")

        return ". ".join(combined_parts)

    def auto_compress_old_memories(self, days_threshold: int = 7) -> Dict:
        """Automatically compress old memories to save space"""
        old_memories = self.db.get_recent_memories(limit=1000, since_days=days_threshold)

        if len(old_memories) < 10:  # Don't compress if too few memories
            return {'status': 'skipped', 'reason': 'insufficient_memories'}

        # Compress the memories
        compression_result = self.compress_conversation(old_memories)

        # Store the summary
        if compression_result['compression_ratio'] < self.compression_threshold:
            summary_id = self.db.add_summary(
                summary_text=compression_result['summary'],
                memory_ids=[m['id'] for m in old_memories],
                compression_ratio=compression_result['compression_ratio']
            )

            return {
                'status': 'compressed',
                'summary_id': summary_id,
                'compression_ratio': compression_result['compression_ratio'],
                'original_count': compression_result['original_count'],
                'summary': compression_result['summary'][:200] + "..."
            }
        else:
            return {
                'status': 'not_compressed',
                'reason': 'compression_ratio_too_high',
                'compression_ratio': compression_result['compression_ratio']
            }