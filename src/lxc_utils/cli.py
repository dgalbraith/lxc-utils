"""Main CLI module for lxc-utils."""

import sys
from argparse import ArgumentParser, Namespace
from typing import List, Optional

from .commands.registry import CommandRegistry


class LxcUtilsCLI:
    """Main CLI class for lxc-utils."""
    
    def __init__(self) -> None:
        self.registry = CommandRegistry()
        self.parser = self._create_parser()
    
    def _create_parser(self) -> ArgumentParser:
        """Create the main argument parser."""
        parser = ArgumentParser(
            prog="lxc-utils",
            description="Utilities for remapping UID/GID ranges in LXC container filesystems.",
            epilog="Use 'lxc-utils <command> --help' for command-specific help."
        )
        
        parser.add_argument(
            "--version",
            action="version",
            version="%(prog)s 0.1.0"
        )
        
        parser.add_argument(
            "--verbose", "-v",
            action="store_true",
            help="Enable verbose output"
        )
        
        parser.add_argument(
            "--quiet", "-q",
            action="store_true",
            help="Suppress non-error output"
        )
        
        # Create subparsers for commands
        subparsers = parser.add_subparsers(
            dest="command",
            title="commands",
            description="Available commands",
            help="Command to run"
        )
        
        # Register all commands with their subparsers
        for command_name, command in self.registry.get_commands().items():
            subparser = subparsers.add_parser(
                command_name,
                help=command.description,
                description=command.description
            )
            command.configure_parser(subparser)
        
        return parser
    
    def parse_args(self, args: Optional[List[str]] = None) -> Namespace:
        """Parse command line arguments."""
        return self.parser.parse_args(args)
    
    def run(self, args: Optional[List[str]] = None) -> int:
        """Run the CLI with given arguments."""
        parsed_args = self.parse_args(args)
        
        if not parsed_args.command:
            self.parser.print_help()
            return 1
        
        try:
            command = self.registry.get_command(parsed_args.command)
            return command.execute(parsed_args)
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
        except KeyboardInterrupt:
            print("\nOperation cancelled by user.", file=sys.stderr)
            return 130
        except Exception as e:
            print(f"Unexpected error: {e}", file=sys.stderr)
            return 1


def main() -> int:
    """Main entry point for the CLI."""
    cli = LxcUtilsCLI()
    return cli.run()