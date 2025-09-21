"""Test CLI functionality."""

from lxc_utils.cli import LxcUtilsCLI


def test_cli_initialization():
    """Test that CLI initializes correctly."""
    cli = LxcUtilsCLI()
    assert cli.registry is not None
    assert cli.parser is not None


def test_cli_help():
    """Test that CLI shows help when no command is provided."""
    cli = LxcUtilsCLI()
    result = cli.run([])
    assert result == 1  # Should exit with error code when no command


def test_available_commands():
    """Test that expected commands are available."""
    cli = LxcUtilsCLI()
    commands = cli.registry.get_command_names()
    expected_commands = ["remap"]
    
    for cmd in expected_commands:
        assert cmd in commands
    
    # Ensure we only have the expected commands
    assert len(commands) == len(expected_commands)


def test_command_parsing():
    """Test that commands parse correctly."""
    cli = LxcUtilsCLI()
    
    # Test remap command
    args = cli.parse_args(["remap", "/tmp/test", "--from-base", "100000", "--to-base", "50000000", "--dry-run"])
    assert args.command == "remap"
    assert args.base_directory == "/tmp/test"
    assert args.from_base == 100000
    assert args.to_base == 50000000
    assert args.dry_run is True


def test_command_execution():
    """Test that commands execute without error."""
    cli = LxcUtilsCLI()
    
    # Test that remap command executes (will fail due to missing directory, but should parse correctly)
    result = cli.run(["remap", "/nonexistent", "--from-base", "100000", "--to-base", "50000000"])
    assert result == 1  # Should fail due to nonexistent directory