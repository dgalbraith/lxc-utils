# API Documentation

## Using lxc-utils as a Python Library

While primarily designed as a CLI tool, lxc-utils can also be used as a Python library.

## Basic Usage

```python
from lxc_utils.commands.remap import RemapCommand
from argparse import Namespace

# Create command instance
remap_cmd = RemapCommand()

# Create arguments (normally parsed from CLI)
args = Namespace(
    base_directory="/path/to/container/rootfs",
    from_base=100000,
    to_base=50000000,
    range_size=65536,
    dry_run=True,
    verbose=False,
    exclude=None,
    uid_only=False,
    gid_only=False
)

# Execute the command
exit_code = remap_cmd.execute(args)
```

## Command Classes

### BaseCommand

Abstract base class for all commands.

```python
class BaseCommand(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """Return the command name."""
        
    @property
    @abstractmethod  
    def description(self) -> str:
        """Return the command description."""
        
    @abstractmethod
    def configure_parser(self, parser: ArgumentParser) -> None:
        """Configure the argument parser for this command."""
        
    @abstractmethod
    def execute(self, args: Namespace) -> int:
        """Execute the command with parsed arguments.
        
        Returns:
            Exit code (0 for success, non-zero for error)
        """
```

### RemapCommand

Main command for UID/GID remapping operations.

#### Methods

##### `execute(args: Namespace) -> int`

Execute the remap operation.

**Parameters:**
- `args`: Namespace containing parsed command arguments

**Returns:**
- `int`: Exit code (0 = success, 1 = error)

**Arguments in Namespace:**
- `base_directory` (str): Path to remap
- `from_base` (int): Source UID/GID base
- `to_base` (int): Target UID/GID base  
- `range_size` (int): Size of ID range (default: 65536)
- `dry_run` (bool): Preview mode if True
- `verbose` (bool): Detailed output if True
- `exclude` (list[str] | None): Exclusion patterns
- `uid_only` (bool): Only remap UIDs if True
- `gid_only` (bool): Only remap GIDs if True

#### Internal Methods

##### `_remap_filesystem(...) -> int`

Core filesystem remapping logic.

##### `_remap_file(...) -> bool`

Remap a single file's UID/GID.

##### `_remap_acl(path: str, offset: int, acl_type: int) -> None`

Update POSIX ACL entries.

##### `_should_exclude(path: str, patterns: list[str]) -> bool`

Check if path matches exclusion patterns.

## Registry System

### CommandRegistry

Manages available commands.

```python
from lxc_utils.commands.registry import CommandRegistry

registry = CommandRegistry()

# Get available command names
commands = registry.get_command_names()

# Get command instance
remap_cmd = registry.get_command("remap")

# Get all commands
all_commands = registry.get_commands()
```

## CLI Integration

### LxcUtilsCLI

Main CLI class.

```python
from lxc_utils.cli import LxcUtilsCLI

cli = LxcUtilsCLI()

# Parse arguments
args = cli.parse_args(["remap", "/path", "--from-base", "100000", "--to-base", "50000000"])

# Run with arguments
exit_code = cli.run(["remap", "/path", "--from-base", "100000", "--to-base", "50000000"])
```

## Error Handling

Commands return standard exit codes:
- `0`: Success
- `1`: General error (invalid arguments, permission denied, etc.)
- `130`: Interrupted by user (Ctrl+C)

Exceptions are caught and converted to appropriate exit codes with user-friendly error messages.

## Thread Safety

The current implementation is **not thread-safe**. If you need to run multiple operations concurrently:

1. Use separate process instances
2. Ensure operations target different filesystems
3. Coordinate access to shared resources

## Examples

### Programmatic Dry Run

```python
from lxc_utils.commands.remap import RemapCommand
from argparse import Namespace
import sys

def check_remap_impact(container_path: str, from_base: int, to_base: int) -> dict:
    """Check what a remap operation would change."""
    
    cmd = RemapCommand()
    args = Namespace(
        base_directory=container_path,
        from_base=from_base,
        to_base=to_base,
        range_size=65536,
        dry_run=True,
        verbose=True,
        exclude=None,
        uid_only=False,
        gid_only=False
    )
    
    # Capture output (you might want to redirect stdout)
    result = cmd.execute(args)
    
    return {
        "success": result == 0,
        "exit_code": result
    }
```

### Custom Exclusion Logic

```python
class CustomRemapCommand(RemapCommand):
    """Custom remap command with additional exclusion logic."""
    
    def _should_exclude(self, path: str, patterns: list[str]) -> bool:
        # Call parent implementation
        if super()._should_exclude(path, patterns):
            return True
            
        # Add custom exclusion logic
        if path.startswith('special/'):
            return True
            
        return False
```

### Batch Operations

```python
from lxc_utils.commands.remap import RemapCommand
from argparse import Namespace

def batch_remap(containers: list[str], from_base: int, to_base: int) -> dict:
    """Remap multiple containers."""
    
    results = {}
    cmd = RemapCommand()
    
    for container in containers:
        args = Namespace(
            base_directory=f"/var/lib/lxc/{container}/rootfs",
            from_base=from_base,
            to_base=to_base,
            range_size=65536,
            dry_run=False,
            verbose=False,
            exclude=["var/log/*", "tmp/*"],
            uid_only=False,
            gid_only=False
        )
        
        result = cmd.execute(args)
        results[container] = {
            "success": result == 0,
            "exit_code": result
        }
        
        if result != 0:
            print(f"Failed to remap {container}")
            
    return results
```