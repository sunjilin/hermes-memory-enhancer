# Contributing to Hermes Memory Enhancer

Thank you for your interest in contributing to the Hermes Memory Enhancer! This document provides guidelines and instructions for contributing to this project.

## 🎯 Code of Conduct

We are committed to providing a welcoming and inspiring community for all. Please be respectful and constructive in all interactions.

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- Hermes Agent framework
- Git
- Basic understanding of memory systems and AI agents

### Development Setup

1. **Fork and Clone**
   ```bash
   git clone https://github.com/your-username/hermes-memory-enhancer.git
   cd hermes-memory-enhancer
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # Development dependencies
   ```

3. **Setup Hermes Integration**
   ```bash
   # Copy to your Hermes skills directory
   cp -r memory-enhancer/ ~/AppData/Local/hermes/hermes-agent/skills/
   ```

4. **Run Tests**
   ```bash
   python -m pytest tests/ -v
   ```

## 📝 How to Contribute

### Reporting Bugs

1. **Check Existing Issues**: Search the [issue tracker](https://github.com/your-username/hermes-memory-enhancer/issues) first
2. **Create New Issue**: If not found, create a new issue with:
   - Clear, descriptive title
   - Detailed description of the problem
   - Steps to reproduce
   - Expected vs actual behavior
   - System information (OS, Python version, Hermes version)
   - Screenshots if applicable

### Feature Requests

- Describe the feature and its benefits
- Explain how it would work
- Provide use cases
- Consider potential implementation approaches

### Pull Requests

1. **Fork the Repository**
2. **Create a Feature Branch**
   ```bash
   git checkout -b feature/amazing-feature
   ```
3. **Make Your Changes**
   - Follow the coding style guide
   - Add tests for new functionality
   - Update documentation
   - Ensure all tests pass
4. **Commit Your Changes**
   ```bash
   git commit -m "Add: amazing feature"
   ```
5. **Push to Your Fork**
   ```bash
   git push origin feature/amazing-feature
   ```
6. **Submit a Pull Request**
   - Fill out the PR template
   - Link related issues
   - Provide clear description of changes

## 💻 Development Guidelines

### Coding Style

- **Python**: Follow PEP 8 guidelines
- **Documentation**: Use Google-style docstrings
- **Type Hints**: Use type hints for function parameters and return values
- **Comments**: Write clear, concise comments for complex logic

### Project Structure

```
src/
├── memory_db.py           # Database layer
├── memory_manager.py      # Core memory logic
├── semantic_search.py     # Search functionality
├── memory_compressor.py   # Compression logic
└── hermes_integration.py  # Hermes integration

web/
├── app.py                 # Flask application
├── templates/             # HTML templates
└── static/                # Static assets
```

### Testing

- Write unit tests for new functionality
- Test edge cases and error conditions
- Ensure backward compatibility
- Use pytest for testing framework

### Documentation

- Update README.md for user-facing changes
- Update CHANGELOG.md for all changes
- Add inline code documentation
- Create examples for new features

## 🔧 Areas for Contribution

### High Priority

1. **Performance Optimization**
   - Database query optimization
   - Memory usage reduction
   - Search speed improvements

2. **Enhanced Search**
   - Better semantic understanding
   - Advanced filtering options
   - Fuzzy matching improvements

3. **Web UI Enhancements**
   - Better visualization
   - Mobile optimization
   - Dark mode support

4. **Integration Improvements**
   - Better Hermes compatibility
   - Plugin system integration
   - Configuration management

### Feature Ideas

- Vector database integration
- Advanced ML models for memory ranking
- Memory visualization
- Export/import functionality
- Backup and sync capabilities
- Advanced privacy controls
- Memory analytics dashboard
- API rate limiting
- Multi-language support

## 📋 Pull Request Process

1. **Update Documentation**
   - Update README.md if needed
   - Update CHANGELOG.md
   - Add/update comments

2. **Add Tests**
   - Unit tests for new features
   - Integration tests if applicable
   - Test coverage should not decrease

3. **Ensure Code Quality**
   - Run linters (flake8, black)
   - Run type checkers (mypy)
   - All tests must pass

4. **Update Version**
   - Update version in relevant files
   - Follow semantic versioning

5. **Submit PR**
   - Use the PR template
   - Provide clear description
   - Link related issues
   - Request review

## 🎯 Review Process

1. **Automated Checks**
   - CI/CD pipeline runs
   - Tests pass
   - Code quality checks

2. **Code Review**
   - At least one maintainer review
   - Address feedback
   - Make requested changes

3. **Merge**
   - Squash and merge
   - Update main branch
   - Close related issues

## 📚 Resources

- [Hermes Agent Documentation](https://hermes-agent.readthedocs.io/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [SQLite Documentation](https://sqlite.org/docs.html)
- [Python Best Practices](https://docs.python-guide.org/)

## 📞 Getting Help

- **Issues**: For bugs and feature requests
- **Discussions**: For questions and ideas
- **Pull Requests**: For code contributions

## 🙏 Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes
- Project documentation

## 📄 License

By contributing to Hermes Memory Enhancer, you agree that your contributions will be licensed under the MIT License.

---

**Thank you for contributing to Hermes Memory Enhancer!** 🎉