#!/usr/bin/env python3
"""
Hermes Memory Enhancer Skill
Advanced persistent memory system with semantic search and intelligent context injection
"""

import os
import sys
import json
import time
from typing import Dict, List, Any

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from hermes_integration import HermesMemoryEnhancer

class MemoryEnhancerSkill:
    """Main skill class for Hermes integration"""

    def __init__(self):
        self.enhancer = None
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Load skill configuration"""
        # Default configuration
        default_config = {
            'memory_enabled': True,
            'max_memory_size': 10000,
            'retention_days': 30,
            'compression_threshold': 0.8,
            'search_provider': 'semantic',
            'web_ui_port': 37778,
            'web_ui_enabled': True,
            'auto_inject': True,
            'private_tag': '<private>',
            'context_limit': 2000,
            'summary_model': 'google/gemini-3-flash-preview'
        }

        # Try to load from skill.yaml if it exists
        skill_yaml_path = os.path.join(os.path.dirname(__file__), 'skill.yaml')
        if os.path.exists(skill_yaml_path):
            try:
                import yaml
                with open(skill_yaml_path, 'r') as f:
                    yaml_config = yaml.safe_load(f)
                    if yaml_config and 'config' in yaml_config:
                        default_config.update(yaml_config['config'])
            except Exception as e:
                print(f"Warning: Could not load skill.yaml config: {e}")

        return default_config

    def initialize(self, hermes_context: Dict[str, Any]) -> Dict[str, Any]:
        """Initialize the skill"""
        try:
            self.enhancer = HermesMemoryEnhancer(self.config)
            result = self.enhancer.initialize()

            if result['status'] == 'success':
                print(f"✅ Memory Enhancer initialized: {result['message']}")
                if 'web_ui_url' in result:
                    print(f"🌐 Web UI: {result['web_ui_url']}")

            return result

        except Exception as e:
            error_result = {
                'status': 'error',
                'message': f'Failed to initialize Memory Enhancer: {str(e)}'
            }
            print(f"❌ {error_result['message']}")
            return error_result

    def on_user_message(self, message: str, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """Handle user messages"""
        if not self.enhancer:
            return {'status': 'error', 'message': 'Memory Enhancer not initialized'}

        result = self.enhancer.process_user_message(message, metadata)

        # If context was injected, return it for Hermes to use
        if result.get('status') == 'success' and 'injected_context' in result:
            return {
                'status': 'success',
                'memory_stored': True,
                'context_to_inject': result['injected_context'],
                'memory_id': result.get('memory_id')
            }

        return result

    def on_assistant_message(self, message: str, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """Handle assistant messages"""
        if not self.enhancer:
            return {'status': 'error', 'message': 'Memory Enhancer not initialized'}

        return self.enhancer.process_assistant_message(message, metadata)

    def on_command(self, command: str, args: List[str]) -> Dict[str, Any]:
        """Handle skill commands"""
        if not self.enhancer:
            return {'status': 'error', 'message': 'Memory Enhancer not initialized'}

        result = self.enhancer.handle_command(command, args)

        # Format command results for Hermes
        if result['status'] == 'success':
            if command == 'search' and 'results' in result:
                # Format search results nicely
                formatted_results = []
                for i, mem in enumerate(result['results'][:5], 1):  # Show top 5
                    timestamp = time.strftime('%Y-%m-%d %H:%M', time.localtime(mem['timestamp']))
                    formatted_results.append(
                        f"{i}. [{mem['message_type']}] {mem['content'][:100]}... ({timestamp})"
                    )

                response_text = f"Found {result['count']} memories:\n" + "\n".join(formatted_results)
                return {
                    'status': 'success',
                    'response': response_text,
                    'data': result
                }

            elif command == 'stats' and 'stats' in result:
                stats = result['stats']
                response_text = (
                    f"📊 Memory Statistics:\n"
                    f"Total Memories: {stats.get('total_memories', 0)}\n"
                    f"Private Memories: {stats.get('private_memories', 0)}\n"
                    f"Database Size: {stats.get('database_size_bytes', 0) / 1024:.1f} KB"
                )
                return {
                    'status': 'success',
                    'response': response_text,
                    'data': result
                }

        return result

    def get_context_suggestion(self, current_query: str) -> str:
        """Get context suggestion for current query"""
        if not self.enhancer:
            return ""

        context = self.enhancer.get_context_suggestion(current_query)
        return context if context else ""

    def cleanup(self) -> Dict[str, Any]:
        """Cleanup and shutdown"""
        if not self.enhancer:
            return {'status': 'skipped', 'message': 'Memory Enhancer not initialized'}

        return self.enhancer.shutdown()

    def get_help_text(self) -> str:
        """Get help text for the skill"""
        return """
🧠 Memory Enhancer Skill

Commands:
• mem-search <query> - Search through conversation memories
• mem-stats - Show memory statistics
• mem-cleanup - Clean up old memories
• mem-web - Open memory web interface

Features:
• Automatic memory storage of conversations
• Semantic search through memories
• Context injection for relevant information
• Web UI for memory management
• Privacy controls with <private> tags
• Memory compression and cleanup

The skill automatically:
• Stores your conversations for future reference
• Suggests relevant context when needed
• Provides intelligent search capabilities
• Maintains privacy with private memory tags
        """.strip()

def main():
    """Standalone test function"""
    skill = MemoryEnhancerSkill()

    # Initialize
    print("🚀 Initializing Memory Enhancer Skill...")
    init_result = skill.initialize({})
    print(json.dumps(init_result, indent=2))

    if init_result['status'] == 'success':
        # Test user message
        print("\n💬 Testing user message processing...")
        user_result = skill.on_user_message(
            "I'm working on a Python project to build a memory system. The key features include semantic search and context injection. <private>This is sensitive information</private>"
        )
        print(json.dumps(user_result, indent=2))

        # Test assistant message
        print("\n🤖 Testing assistant message processing...")
        assistant_result = skill.on_assistant_message(
            "That sounds like a great project! I can help you implement semantic search using vector embeddings and context injection for better conversation continuity."
        )
        print(json.dumps(assistant_result, indent=2))

        # Test search
        print("\n🔍 Testing memory search...")
        search_result = skill.on_command('search', ['semantic search'])
        print(json.dumps(search_result, indent=2))

        # Test stats
        print("\n📊 Testing statistics...")
        stats_result = skill.on_command('stats', [])
        print(json.dumps(stats_result, indent=2))

        # Cleanup
        print("\n🧹 Cleaning up...")
        cleanup_result = skill.cleanup()
        print(json.dumps(cleanup_result, indent=2))

if __name__ == '__main__':
    main()