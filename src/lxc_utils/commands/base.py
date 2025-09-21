"""Base command interface for lxc-utils commands."""

from abc import ABC, abstractmethod
from argparse import ArgumentParser, Namespace


class BaseCommand(ABC):
    """Abstract base class for all commands."""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Return the command name."""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """Return the command description."""
        pass
    
    @abstractmethod
    def configure_parser(self, parser: ArgumentParser) -> None:
        """Configure the argument parser for this command."""
        pass
    
    @abstractmethod
    def execute(self, args: Namespace) -> int:
        """Execute the command with parsed arguments.
        
        Returns:
            Exit code (0 for success, non-zero for error)
        """
        pass