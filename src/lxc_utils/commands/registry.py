"""Command registry for lxc-utils."""

from typing import Dict, Type

from .base import BaseCommand
from .remap import RemapCommand


class CommandRegistry:
    """Registry for all available commands."""
    
    def __init__(self) -> None:
        self._commands: Dict[str, Type[BaseCommand]] = {}
        self._register_commands()
    
    def _register_commands(self) -> None:
        """Register all available commands."""
        commands = [
            RemapCommand,
        ]
        
        for command_class in commands:
            command = command_class()
            self._commands[command.name] = command_class
    
    def get_command(self, name: str) -> BaseCommand:
        """Get a command instance by name."""
        if name not in self._commands:
            raise ValueError(f"Unknown command: {name}")
        return self._commands[name]()
    
    def get_command_names(self) -> list[str]:
        """Get list of all available command names."""
        return list(self._commands.keys())
    
    def get_commands(self) -> Dict[str, BaseCommand]:
        """Get all command instances."""
        return {name: cls() for name, cls in self._commands.items()}