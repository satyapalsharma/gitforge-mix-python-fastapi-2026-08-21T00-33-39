# Contributing

Thank you for your interest in contributing to the Team Task & Sprint Management API!

## Development Setup

1. Fork and clone the repository.
2. Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux / macOS
   .venv\Scripts\activate     # Windows
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and adjust values if needed.
5. Run the development server:
   ```bash
   uvicorn app.main:app --reload
   ```

## Running Tests

```bash
pytest
```

For coverage:
```bash
pytest --cov=app
```

## Code Style

- Follow [PEP 8](https://peps.python.org/pep-0008/).
- Use type hints for function signatures.
- Keep functions small and focused.
- Write docstrings for public modules, classes, and functions.
- Use `ruff` or `flake8` for linting and `black` for formatting if configured.

## Pull Request Guidelines

- Create a feature branch from `main`.
- Keep PRs focused on a single concern.
- Update documentation when necessary.
- Ensure all tests pass.
- Write a clear PR description referencing related issues.
- Follow the pull request template.
