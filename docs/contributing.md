# Contributing to LXC Utils

Thank you for your interest in contributing to LXC Utils! This document provides guidelines for contributing to the project.

## Development Setup

### Prerequisites

- Python 3.13+
- Poetry for dependency management
- Git

### Setup

1. **Fork and Clone**
   ```bash
   git clone https://github.com/your-username/lxc-utils.git
   cd lxc-utils
   ```

2. **Install Dependencies**
   ```bash
   poetry install
   
   # Install optional dependencies for full functionality
   poetry add pylibacl
   ```

3. **Verify Setup**
   ```bash
   poetry run pytest
   poetry run lxc-utils --help
   ```

## Development Workflow

### 1. Create a Branch
```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-fix-name
```

### 2. Make Changes

Follow these guidelines:
- **Code Style**: Follow PEP 8
- **Type Hints**: Use type hints for all functions
- **Docstrings**: Document all public functions and classes
- **Tests**: Add tests for new functionality

### 3. Run Tests
```bash
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=lxc_utils

# Run specific test file
poetry run pytest tests/test_remap.py

# Run with verbose output
poetry run pytest -v
```

### 4. Code Quality Checks
```bash
# Format code
poetry run black src/ tests/

# Sort imports
poetry run isort src/ tests/

# Type checking
poetry run mypy src/

# Linting
poetry run flake8 src/ tests/
```

### 5. Commit Changes
```bash
git add .
git commit -m "feat: add new feature"
# or
git commit -m "fix: resolve issue with X"
```

Use conventional commit messages:
- `feat:` for new features
- `fix:` for bug fixes
- `docs:` for documentation changes
- `test:` for test changes
- `refactor:` for code refactoring

### 6. Submit Pull Request

1. Push your branch to your fork
2. Create a pull request to the main repository
3. Fill out the pull request template
4. Wait for review

## Adding New Commands

### 1. Create Command Class

Create a new file `src/lxc_utils/commands/your_command.py`:

```python
"""Your command description."""

from argparse import ArgumentParser, Namespace
from .base import BaseCommand

class YourCommand(BaseCommand):
    """Command to do something useful."""
    
    @property
    def name(self) -> str:
        return "your-command"
    
    @property
    def description(self) -> str:
        return "Description of what your command does"
    
    def configure_parser(self, parser: ArgumentParser) -> None:
        """Configure the argument parser."""
        parser.add_argument(
            "required_arg",
            help="Description of required argument"
        )
        parser.add_argument(
            "--optional-flag",
            action="store_true",
            help="Description of optional flag"
        )
    
    def execute(self, args: Namespace) -> int:
        """Execute the command."""
        try:
            # Your command logic here
            print(f"Processing {args.required_arg}")
            return 0
        except Exception as e:
            print(f"Error: {e}")
            return 1
```

### 2. Register Command

Add your command to `src/lxc_utils/commands/registry.py`:

```python
from .your_command import YourCommand

# Add to the commands list
commands = [
    RemapCommand,
    YourCommand,  # Add here
]
```

### 3. Add Tests

Create `tests/test_your_command.py`:

```python
"""Test your command."""

from argparse import ArgumentParser
from lxc_utils.commands.your_command import YourCommand

def test_your_command_basic():
    """Test basic functionality."""
    cmd = YourCommand()
    assert cmd.name == "your-command"
    assert cmd.description == "Description of what your command does"

def test_your_command_parser():
    """Test argument parsing."""
    cmd = YourCommand()
    parser = ArgumentParser()
    cmd.configure_parser(parser)
    
    args = parser.parse_args(["test_arg", "--optional-flag"])
    assert args.required_arg == "test_arg"
    assert args.optional_flag is True

def test_your_command_execution():
    """Test command execution."""
    cmd = YourCommand()
    parser = ArgumentParser()
    cmd.configure_parser(parser)
    
    args = parser.parse_args(["test_arg"])
    result = cmd.execute(args)
    assert result == 0
```

### 4. Update Documentation

- Add command to README.md
- Add examples to docs/examples.md
- Update CLI help text if needed

## Testing Guidelines

### Test Structure

```
tests/
├── conftest.py              # Shared test configuration
├── test_cli.py              # CLI integration tests
├── test_your_command.py     # Command-specific tests
└── test_utils.py            # Utility function tests
```

### Test Categories

1. **Unit Tests**: Test individual functions
2. **Integration Tests**: Test command execution
3. **CLI Tests**: Test command-line interface

### Writing Good Tests

```python
def test_function_name():
    """Clear description of what is being tested."""
    # Arrange
    input_data = "test input"
    expected_output = "expected result"
    
    # Act
    result = function_under_test(input_data)
    
    # Assert
    assert result == expected_output

def test_error_handling():
    """Test that errors are handled correctly."""
    with pytest.raises(ValueError, match="expected error message"):
        function_that_should_fail()
```

### Mock Usage

For testing file system operations:

```python
from unittest.mock import patch, MagicMock

def test_with_mocked_filesystem():
    """Test filesystem operations with mocks."""
    with patch('os.lstat') as mock_lstat:
        mock_stat = MagicMock()
        mock_stat.st_uid = 1000
        mock_stat.st_gid = 1000
        mock_lstat.return_value = mock_stat
        
        # Test your function that uses os.lstat
        result = your_function("/fake/path")
        assert result is not None
```

## Code Style Guidelines

### Python Style

- Follow PEP 8
- Use type hints for all functions
- Maximum line length: 88 characters (Black default)
- Use descriptive variable names
- Add docstrings to all public functions

### Example Function

```python
def remap_file_ownership(
    file_path: str,
    uid_offset: int,
    gid_offset: int,
    dry_run: bool = False
) -> bool:
    """Remap the ownership of a single file.
    
    Args:
        file_path: Path to the file to remap
        uid_offset: Offset to add to current UID
        gid_offset: Offset to add to current GID
        dry_run: If True, don't make actual changes
        
    Returns:
        True if file was processed successfully
        
    Raises:
        OSError: If file cannot be accessed
    """
    try:
        # Implementation here
        return True
    except OSError as e:
        print(f"Error processing {file_path}: {e}")
        return False
```

### Documentation Style

- Use Google-style docstrings
- Include type information in docstrings
- Provide examples for complex functions
- Keep line length reasonable in docs

## Issue Guidelines

### Reporting Bugs

When reporting bugs, include:

1. **Environment**: OS, Python version, package version
2. **Steps to Reproduce**: Exact commands run
3. **Expected Behavior**: What should happen
4. **Actual Behavior**: What actually happened
5. **Error Messages**: Full error output
6. **Additional Context**: Any relevant details

### Feature Requests

For feature requests, include:

1. **Use Case**: Why is this feature needed?
2. **Proposed Solution**: How should it work?
3. **Alternatives**: Other ways to achieve the goal
4. **Examples**: Example usage of the feature

## Release Process

1. Update version in `pyproject.toml`
2. Update `CHANGELOG.md`
3. Create release notes
4. Tag release: `git tag v0.1.0`
5. Push tag: `git push origin v0.1.0`
6. Build and publish: `poetry build && poetry publish`

## Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Help others learn and grow
- Follow the golden rule

## Getting Help

- 🐛 **Issues**: [GitHub Issues](https://github.com/dgalbraith/lxc-utils/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/dgalbraith/lxc-utils/discussions)
- 📧 **Contact**: maintainer email

Thank you for contributing to LXC Utils!