import os
import sys
import time
import uuid
from typing import Dict, List, Optional
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from .memory_manager import MemoryManager
from .memory_compressor import MemoryCompressor

class HermesMemoryEnhancer:
    """Hermes skill integration for memory enhancement"""

    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.memory_manager = MemoryManager(self.config)
        self.memory_compressor = MemoryCompressor(self.config)
        self.session_id = None
        self.enabled = self.config.get('memory_enabled', True)

        # Web UI configuration
        self.web_ui_port = self.config.get('web_ui_port', 37778)
        self.web_ui_enabled = self.config.get('web_ui_enabled', True)

    def initialize(self):
        """Initialize the memory enhancer skill"""
        if not self.enabled:
            return {'status': 'disabled', 'message': 'Memory enhancer is disabled'}

        try:
            # Start a new session
            self.session_id = str(uuid.uuid4())
            self.memory_manager.start_session(self.session_id)

            # Start Web UI if enabled
            if self.web_ui_enabled:
                self._start_web_ui()

            return {
                'status': 'success',
                'message': f'Memory enhancer initialized with session {self.session_id}',
                'web_ui_url': f'http://localhost:{self.web_ui_port}'
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Failed to initialize memory enhancer: {str(e)}'
            }

    def process_user_message(self, content: str, metadata: Dict = None) -> Dict:
        """Process user message and store in memory"""
        if not self.enabled or not self.session_id:
            return {'status': 'skipped', 'reason': 'not_initialized'}

        try:
            result = self.memory_manager.process_user_message(content, metadata)

            # Auto-inject relevant context for important messages
            if (self.config.get('auto_inject', True) and
                result.get('importance', 0) > 0.6):
                context = self.memory_manager.get_context_for_query(
                    content,
                    max_tokens=self.config.get('context_limit', 2000)
                )
                if context:
                    result['injected_context'] = context

            return result
        except Exception as e:
            return {'status': 'error', 'message': str(e)}

    def process_assistant_message(self, content: str, metadata: Dict = None) -> Dict:
        """Process assistant message and store in memory"""
        if not self.enabled or not self.session_id:
            return {'status': 'skipped', 'reason': 'not_initialized'}

        try:
            return self.memory_manager.process_assistant_message(content, metadata)
        except Exception as e:
            return {'status': 'error', 'message': str(e)}

    def search_memories(self, query: str, limit: int = 10) -> List[Dict]:
        """Search through stored memories"""
        if not self.enabled:
            return []

        try:
            return self.memory_manager.search_memories(query, limit)
        except Exception as e:
            print(f"Memory search error: {e}")
            return []

    def get_context_suggestion(self, current_query: str) -> Optional[str]:
        """Get relevant context to inject into the conversation"""
        if not self.enabled or not self.config.get('auto_inject', True):
            return None

        try:
            context = self.memory_manager.get_context_for_query(
                current_query,
                max_tokens=self.config.get('context_limit', 1000)
            )
            return context if context else None
        except Exception as e:
            print(f"Context suggestion error: {e}")
            return None

    def cleanup_old_memories(self) -> Dict:
        """Clean up old memories based on retention policy"""
        if not self.enabled:
            return {'status': 'skipped', 'reason': 'disabled'}

        try:
            removed_count = self.memory_manager.cleanup_old_memories()
            return {
                'status': 'success',
                'removed_count': removed_count,
                'message': f'Removed {removed_count} old memories'
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}

    def get_statistics(self) -> Dict:
        """Get memory system statistics"""
        if not self.enabled:
            return {'status': 'disabled'}

        try:
            return self.memory_manager.get_statistics()
        except Exception as e:
            return {'status': 'error', 'message': str(e)}

    def _start_web_ui(self):
        """Start the Web UI server"""
        try:
            import threading
            import webbrowser

            def run_web_ui():
                # Import here to avoid circular imports
                from web.app import app
                app.run(host='127.0.0.1', port=self.web_ui_port, debug=False, use_reloader=False)

            # Start Web UI in a separate thread
            web_thread = threading.Thread(target=run_web_ui, daemon=True)
            web_thread.start()

            # Give the server time to start
            time.sleep(2)

            print(f"Memory Enhancer Web UI started at http://localhost:{self.web_ui_port}")

        except Exception as e:
            print(f"Failed to start Web UI: {e}")

    def handle_command(self, command: str, args: List[str]) -> Dict:
        """Handle memory enhancer commands"""
        if not self.enabled:
            return {'status': 'error', 'message': 'Memory enhancer is disabled'}

        try:
            if command == 'search':
                query = ' '.join(args)
                if not query:
                    return {'status': 'error', 'message': 'Search query required'}

                results = self.search_memories(query, limit=10)
                return {
                    'status': 'success',
                    'results': results,
                    'count': len(results)
                }

            elif command == 'stats':
                stats = self.get_statistics()
                return {'status': 'success', 'stats': stats}

            elif command == 'cleanup':
                result = self.cleanup_old_memories()
                return result

            elif command == 'web':
                if self.web_ui_enabled:
                    return {
                        'status': 'success',
                        'message': f'Web UI available at http://localhost:{self.web_ui_port}',
                        'url': f'http://localhost:{self.web_ui_port}'
                    }
                else:
                    return {'status': 'error', 'message': 'Web UI is disabled'}

            else:
                return {'status': 'error', 'message': f'Unknown command: {command}'}

        except Exception as e:
            return {'status': 'error', 'message': str(e)}

    def shutdown(self):
        """Shutdown the memory enhancer"""
        try:
            # Perform final cleanup
            if self.enabled:
                self.cleanup_old_memories()

            return {'status': 'success', 'message': 'Memory enhancer shutdown complete'}
        except Exception as e:
            return {'status': 'error', 'message': str(e)}