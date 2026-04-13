from flask import Flask, render_template, request, jsonify
import os
import sys

# Add the parent directory to the path so we can import our modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.memory_manager import MemoryManager
from src.memory_compressor import MemoryCompressor

app = Flask(__name__, template_folder='templates', static_folder='static')

# Initialize memory systems
memory_manager = MemoryManager()
memory_compressor = MemoryCompressor()

@app.route('/')
def index():
    """Main dashboard page"""
    stats = memory_manager.get_statistics()
    recent_memories = memory_manager.db.get_recent_memories(limit=10)

    return render_template('index.html',
                         stats=stats,
                         recent_memories=recent_memories)

@app.route('/search')
def search_page():
    """Search interface"""
    return render_template('search.html')

@app.route('/api/search', methods=['POST'])
def api_search():
    """API endpoint for memory search"""
    data = request.get_json()
    query = data.get('query', '')
    limit = data.get('limit', 10)

    if not query:
        return jsonify({'error': 'Query is required'}), 400

    results = memory_manager.search_memories(query, limit)

    # Format results for API
    formatted_results = []
    for result in results:
        formatted_results.append({
            'id': result['id'],
            'content': result['content'],
            'timestamp': result['timestamp'].isoformat() if hasattr(result['timestamp'], 'isoformat') else str(result['timestamp']),
            'message_type': result['message_type'],
            'importance_score': result['importance_score'],
            'tags': result.get('tags', [])
        })

    return jsonify({
        'query': query,
        'results': formatted_results,
        'count': len(formatted_results)
    })

@app.route('/api/memories/recent')
def api_recent_memories():
    """API endpoint for recent memories"""
    limit = request.args.get('limit', 20, type=int)
    since_days = request.args.get('since_days', 7, type=int)

    memories = memory_manager.db.get_recent_memories(limit=limit, since_days=since_days)

    formatted_memories = []
    for memory in memories:
        formatted_memories.append({
            'id': memory['id'],
            'content': memory['content'],
            'timestamp': memory['timestamp'].isoformat() if hasattr(memory['timestamp'], 'isoformat') else str(memory['timestamp']),
            'message_type': memory['message_type'],
            'importance_score': memory['importance_score'],
            'tags': memory.get('tags', []),
            'is_private': memory.get('is_private', False)
        })

    return jsonify({
        'memories': formatted_memories,
        'count': len(formatted_memories)
    })

@app.route('/api/memories/<int:memory_id>')
def api_get_memory(memory_id):
    """API endpoint to get a specific memory"""
    # This is a simplified version - in production, you'd want proper error handling
    with memory_manager.db.db.connect() as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute("SELECT * FROM memories WHERE id = ?", (memory_id,))
        memory = cursor.fetchone()

    if not memory:
        return jsonify({'error': 'Memory not found'}), 404

    memory_dict = dict(memory)
    memory_dict['metadata'] = json.loads(memory_dict['metadata'])
    memory_dict['tags'] = json.loads(memory_dict['tags'])

    return jsonify(memory_dict)

@app.route('/api/statistics')
def api_statistics():
    """API endpoint for memory statistics"""
    stats = memory_manager.get_statistics()
    return jsonify(stats)

@app.route('/api/compress', methods=['POST'])
def api_compress():
    """API endpoint to compress old memories"""
    data = request.get_json()
    days_threshold = data.get('days_threshold', 7)

    result = memory_compressor.auto_compress_old_memories(days_threshold)
    return jsonify(result)

@app.route('/api/memories/<int:memory_id>/related')
def api_related_memories(memory_id):
    """API endpoint to get memories related to a specific memory"""
    limit = request.args.get('limit', 5, type=int)

    # Import here to avoid circular imports
    from src.semantic_search import SemanticSearch
    semantic_search = SemanticSearch()

    related_memories = semantic_search.get_related_memories(memory_id, limit)

    formatted_memories = []
    for memory in related_memories:
        formatted_memories.append({
            'id': memory['id'],
            'content': memory['content'],
            'timestamp': memory['timestamp'].isoformat() if hasattr(memory['timestamp'], 'isoformat') else str(memory['timestamp']),
            'message_type': memory['message_type'],
            'relatedness_score': memory.get('relatedness_score', 0)
        })

    return jsonify({
        'related_memories': formatted_memories,
        'count': len(formatted_memories)
    })

@app.route('/api/sessions')
def api_sessions():
    """API endpoint to get unique session IDs"""
    with memory_manager.db.db.connect() as conn:
        cursor = conn.execute("""
            SELECT DISTINCT session_id, MAX(timestamp) as last_activity
            FROM memories
            GROUP BY session_id
            ORDER BY last_activity DESC
            LIMIT 50
        """)

        sessions = []
        for row in cursor.fetchall():
            sessions.append({
                'session_id': row[0],
                'last_activity': datetime.fromtimestamp(row[1]).isoformat()
            })

    return jsonify({'sessions': sessions})

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=37778, debug=True)