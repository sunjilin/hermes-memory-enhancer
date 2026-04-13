# 🧠 Hermes Memory Enhancer

Advanced persistent memory system for Hermes with semantic search and intelligent context injection, inspired by claude-mem but specifically designed for the Hermes ecosystem.

## 🌟 Features

- **🧠 Persistent Memory**: Conversations survive across sessions
- **🔍 Semantic Search**: Natural language search through memories
- **📊 Progressive Disclosure**: Layered memory retrieval with relevance scoring
- **🖥️ Web UI**: Real-time memory management interface at http://localhost:37778
- **🔒 Privacy Control**: Use `<private>` tags to exclude sensitive content
- **⚙️ Context Injection**: Automatic relevant context injection
- **📈 Memory Compression**: Intelligent compression and summarization
- **🏷️ Smart Tagging**: Automatic tag extraction and categorization

## 🚀 Installation

1. **Copy the skill directory** to your Hermes skills folder:
   ```bash
   cp -r memory-enhancer/ ~/AppData/Local/hermes/hermes-agent/skills/
   ```

2. **Install dependencies**:
   ```bash
   cd ~/AppData/Local/hermes/hermes-agent/skills/memory-enhancer
   pip install -r requirements.txt
   ```

3. **Configure Hermes** to load the skill by adding to your `config.yaml`:
   ```yaml
   skills:
     external_dirs:
       - "/path/to/memory-enhancer"
   ```

## 📖 Usage

### Commands

```
mem-search <query>     # Search through memories
mem-stats             # Show memory statistics  
mem-cleanup           # Clean up old memories
mem-web               # Open web interface
```

### Privacy Tags

Mark sensitive content as private:
```
This is sensitive information that should not be stored <private>
```

### Web Interface

Access the web UI at: http://localhost:37778

Features:
- 📊 Dashboard with memory statistics
- 🔍 Advanced search interface
- 📱 Mobile-responsive design
- 📈 Memory analytics

## 🏗️ Architecture

### Core Components

1. **MemoryManager**: Core memory storage and retrieval
2. **SemanticSearch**: Intelligent search with vector similarity
3. **MemoryCompressor**: Automatic compression and summarization
4. **HermesIntegration**: Hermes skill integration layer
5. **WebUI**: Flask-based web interface

### Data Storage

- **SQLite Database**: Local storage with FTS5 full-text search
- **Memory Structure**: Content, metadata, timestamps, importance scores
- **Privacy**: Private memories excluded from search results

## ⚙️ Configuration

Edit `skill.yaml` to customize:

```yaml
config:
  memory_enabled: true          # Enable/disable memory system
  max_memory_size: 10000        # Maximum memories to store
  retention_days: 30            # How long to keep memories
  compression_threshold: 0.8    # When to compress memories
  web_ui_port: 37778           # Web UI port
  auto_inject: true            # Auto-inject relevant context
  context_limit: 2000          # Max tokens for context injection
```

## 🔧 Development

### Project Structure

```
memory-enhancer/
├── main.py              # Main skill entry point
├── skill.yaml           # Skill configuration
├── requirements.txt     # Python dependencies
├── src/
│   ├── memory_db.py     # Database layer
│   ├── memory_manager.py # Core memory logic
│   ├── semantic_search.py # Search functionality
│   ├── memory_compressor.py # Compression logic
│   └── hermes_integration.py # Hermes integration
└── web/
    ├── app.py           # Flask web application
    ├── templates/       # HTML templates
    └── static/          # Static assets
```

### API Endpoints

- `GET /` - Dashboard
- `GET /search` - Search interface
- `POST /api/search` - Search API
- `GET /api/memories/recent` - Recent memories
- `GET /api/statistics` - Memory statistics
- `POST /api/compress` - Compress memories

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

MIT License - see LICENSE file for details.

## 🆘 Support

- Check the [Hermes documentation](https://hermes-agent.readthedocs.io/)
- Open an issue on the Hermes GitHub repository
- Check the troubleshooting section below

## 🔧 Troubleshooting

### Web UI not starting
```bash
# Check if port is available
lsof -i :37778

# Try different port
config:
  web_ui_port: 37779
```

### Memory search not working
```bash
# Check database permissions
ls -la data/memory.db

# Rebuild FTS index
python -c "from src.memory_db import MemoryDatabase; db = MemoryDatabase(); print('Database OK')"
```

### High memory usage
```bash
# Reduce retention period
config:
  retention_days: 7
  max_memory_size: 1000

# Run manual cleanup
mem-cleanup
```

## 🔄 Updates

This skill is designed to be compatible with Hermes updates. Check the changelog regularly for new features and improvements.

---

**Built with ❤️ for the Hermes community**