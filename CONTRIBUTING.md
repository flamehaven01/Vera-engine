# Contributing to VERA Engine

Thank you for your interest in contributing to VERA Engine!

## Development Setup

```bash
# Clone the repository
git clone https://github.com/flamehaven01/Vera-engine
cd Vera-engine

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest tests/
```

## Code Quality

We use several tools to maintain code quality:

```bash
# Format code with black
black vera_engine/

# Check code style
flake8 vera_engine/

# Type checking
mypy vera_engine/

# Run tests with coverage
pytest --cov=vera_engine tests/
```

## Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Format your code with black
7. Commit your changes (`git commit -m 'Add amazing feature'`)
8. Push to your branch (`git push origin feature/amazing-feature`)
9. Open a Pull Request

## Commit Message Guidelines

- Use clear, descriptive commit messages
- Start with a verb in present tense (Add, Fix, Update, etc.)
- Reference issues when applicable (#123)

Examples:
```
Add support for GPU resource limits
Fix hash verification bug in DataFetcher
Update documentation for v0.2 features
```

## Code Style

- Follow PEP 8 guidelines
- Use type hints where appropriate
- Write docstrings for all public functions/classes
- Keep line length to 100 characters (black default)

## Testing

- Write tests for all new features
- Maintain test coverage above 80%
- Include both unit and integration tests
- Test edge cases and error conditions

## Documentation

- Update README.md for user-facing changes
- Update docs/ for detailed documentation
- Include examples for new features
- Add docstrings to all public APIs

## Questions?

Feel free to open an issue or start a discussion!
