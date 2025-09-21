"""Test the remap command."""

import os
import tempfile
from argparse import ArgumentParser
from unittest.mock import patch

from lxc_utils.commands.remap import RemapCommand


def test_remap_command_basic():
    """Test the remap command basic functionality."""
    cmd = RemapCommand()
    assert cmd.name == "remap"
    assert cmd.description == "Remap UID/GID ranges in LXC filesystem"


def test_remap_command_parser():
    """Test the remap command parser configuration."""
    cmd = RemapCommand()
    parser = ArgumentParser()
    cmd.configure_parser(parser)
    
    # Test required arguments
    args = parser.parse_args([
        "/tmp/test",
        "--from-base", "100000",
        "--to-base", "50000000"
    ])
    assert args.base_directory == "/tmp/test"
    assert args.from_base == 100000
    assert args.to_base == 50000000
    assert args.range_size == 65536  # default
    assert args.dry_run is False
    assert args.verbose is False
    assert args.exclude is None
    assert args.uid_only is False
    assert args.gid_only is False
    
    # Test with optional arguments
    args = parser.parse_args([
        "/var/lib/lxc/container/rootfs",
        "--from-base", "100000",
        "--to-base", "50000000",
        "--range-size", "1000",
        "--dry-run",
        "--verbose",
        "--exclude", "*.log",
        "--exclude", "tmp/*",
        "--uid-only"
    ])
    assert args.base_directory == "/var/lib/lxc/container/rootfs"
    assert args.range_size == 1000
    assert args.dry_run is True
    assert args.verbose is True
    assert args.exclude == ["*.log", "tmp/*"]
    assert args.uid_only is True


def test_remap_command_validation():
    """Test command argument validation."""
    cmd = RemapCommand()
    parser = ArgumentParser()
    cmd.configure_parser(parser)
    
    # Test conflicting uid-only and gid-only
    args = parser.parse_args([
        "/tmp/test",
        "--from-base", "100000",
        "--to-base", "50000000",
        "--uid-only",
        "--gid-only"
    ])
    
    result = cmd.execute(args)
    assert result == 1  # Should fail with error


def test_remap_command_nonexistent_directory():
    """Test command with non-existent directory."""
    cmd = RemapCommand()
    parser = ArgumentParser()
    cmd.configure_parser(parser)
    
    args = parser.parse_args([
        "/nonexistent/path",
        "--from-base", "100000",
        "--to-base", "50000000"
    ])
    
    result = cmd.execute(args)
    assert result == 1  # Should fail with error


def test_remap_command_dry_run():
    """Test the remap command in dry-run mode."""
    cmd = RemapCommand()
    
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create a test file
        test_file = os.path.join(temp_dir, "test.txt")
        with open(test_file, "w") as f:
            f.write("test content")
        
        # Mock os.lstat to return specific UID/GID
        with patch('os.lstat') as mock_lstat:
            mock_stat = type('MockStat', (), {
                'st_uid': 100000,
                'st_gid': 100001,
                'st_mode': 0o644,
                'st_dev': 123,
                'st_ino': 456
            })()
            mock_lstat.return_value = mock_stat
            
            parser = ArgumentParser()
            cmd.configure_parser(parser)
            
            args = parser.parse_args([
                temp_dir,
                "--from-base", "100000",
                "--to-base", "50000000",
                "--dry-run"
            ])
            
            result = cmd.execute(args)
            assert result == 0


def test_should_exclude():
    """Test the exclude pattern functionality."""
    cmd = RemapCommand()
    
    # Test basic pattern matching
    assert cmd._should_exclude("test.log", ["*.log"]) is True
    assert cmd._should_exclude("test.txt", ["*.log"]) is False
    assert cmd._should_exclude("tmp/file.txt", ["tmp/*"]) is True
    assert cmd._should_exclude("var/tmp/file.txt", ["tmp/*"]) is False
    
    # Test multiple patterns
    patterns = ["*.log", "tmp/*", "cache"]
    assert cmd._should_exclude("debug.log", patterns) is True
    assert cmd._should_exclude("tmp/data.txt", patterns) is True
    assert cmd._should_exclude("cache", patterns) is True
    assert cmd._should_exclude("data.txt", patterns) is False


def test_remap_offset_calculation():
    """Test offset calculation in different scenarios."""
    cmd = RemapCommand()
    parser = ArgumentParser()
    cmd.configure_parser(parser)
    
    # Test positive offset (increase)
    with tempfile.TemporaryDirectory() as temp_dir:
        args = parser.parse_args([
            temp_dir,
            "--from-base", "100000",
            "--to-base", "50000000",
            "--dry-run"
        ])
        
        # Should not fail on valid directory
        result = cmd.execute(args)
        assert result == 0
    
    # Test negative offset (decrease) 
    with tempfile.TemporaryDirectory() as temp_dir:
        args = parser.parse_args([
            temp_dir,
            "--from-base", "50000000", 
            "--to-base", "100000",
            "--dry-run"
        ])
        
        result = cmd.execute(args)
        assert result == 0