# Contributing to VoiceForge Studio

Thank you for your interest in contributing to VoiceForge Studio! 🎙️

## Development Setup

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/VoiceForge-Studio.git`
3. Install dependencies: `pip install -r requirements.txt`
4. Install dev dependencies: `pip install pytest pytest-asyncio`
5. Run tests: `python -m pytest tests/ -v`

## Code Style

- Follow PEP 8 conventions
- Use type hints where possible
- Add docstrings to all public functions and classes
- Keep functions focused and under 50 lines when possible

## Pull Request Process

1. Create a feature branch: `git checkout -b feature/your-feature-name`
2. Make your changes and add tests
3. Ensure all tests pass: `python -m pytest tests/ -v`
4. Commit with conventional commit messages:
   - `feat: add new feature`
   - `fix: fix bug`
   - `docs: update documentation`
   - `refactor: code refactoring`
5. Push and open a Pull Request

## Issue Reporting

When reporting issues, please include:
- Python version
- Operating system
- Steps to reproduce
- Expected vs actual behavior
- Error messages/stack traces

## Feature Requests

Feature requests are welcome! Please open an issue with:
- Clear description of the feature
- Use case / motivation
- Proposed API or behavior (if any)

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
