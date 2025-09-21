# Technical Documentation

## Architecture

### Command Pattern Implementation

The project uses a command pattern architecture that makes it easy to extend:

```
src/lxc_utils/
├── cli.py                  # Main CLI entry point
├── commands/
│   ├── base.py            # BaseCommand abstract class
│   ├── registry.py        # Command registry and discovery
│   └── remap.py           # Remap command implementation
```

### Key Components

#### BaseCommand Class
All commands inherit from `BaseCommand` which defines the interface:

```python
class BaseCommand(ABC):
    @property
    @abstractmethod
    def name(self) -> str: ...
    
    @property  
    @abstractmethod
    def description(self) -> str: ...
    
    @abstractmethod
    def configure_parser(self, parser: ArgumentParser) -> None: ...
    
    @abstractmethod
    def execute(self, args: Namespace) -> int: ...
```

#### Command Registry
The `CommandRegistry` class automatically discovers and registers commands:

```python
# Adding a new command is as simple as:
# 1. Create new command class inheriting from BaseCommand
# 2. Add it to the registry's command list
# 3. Import it in registry.py
```

## Remap Command Internals

### Algorithm Overview

1. **Validation**: Check arguments and directory existence
2. **Walk Filesystem**: Use `os.walk()` to traverse directory tree
3. **Filter Files**: Apply exclusion patterns
4. **Process Inodes**: Track processed inodes to handle hard links
5. **Remap IDs**: Change UID/GID if in target range
6. **Update ACLs**: Remap POSIX ACL entries if pylibacl available
7. **Restore Permissions**: Restore file mode after chown

### Hard Link Handling

The algorithm tracks `(device, inode)` tuples to ensure each file is processed only once:

```python
seen_inodes: set[tuple[int, int]] = set()

# For each file:
inode_key = (file_stat.st_dev, file_stat.st_ino)
if inode_key in seen_inodes:
    return False  # Skip, already processed
seen_inodes.add(inode_key)
```

### ACL Processing

When `pylibacl` is available, the tool also remaps ACL entries:

```python
def _remap_acl(self, path: str, offset: int, acl_type: int) -> None:
    acl = posix1e.ACL(file=path, type=acl_type)
    for entry in acl:
        if entry.tag_type in (posix1e.ACL_USER, posix1e.ACL_GROUP):
            entry.qualifier += offset
    acl.write(path, type=acl_type)
```

### Safety Mechanisms

1. **Dry Run Mode**: All operations can be previewed
2. **Range Validation**: Only IDs in specified range are changed
3. **Error Isolation**: Individual file errors don't stop the process
4. **Permission Preservation**: File modes restored after chown
5. **Symlink Safety**: Uses `follow_symlinks=False`

## Performance Considerations

### Memory Usage
- Tracks inode set in memory (8 bytes per inode)
- For 1M files: ~8MB memory usage
- No other significant memory overhead

### I/O Patterns
- Sequential directory traversal
- One `lstat()` call per file
- One `lchown()` call per modified file
- ACL operations add additional I/O

### Optimization Opportunities
- Could use `os.scandir()` instead of `os.walk()` for better performance
- Batch ACL operations where possible
- Parallel processing for very large filesystems (with careful coordination)

## Error Handling

### Recoverable Errors
- Individual file permission errors
- ACL update failures
- Invalid symlinks

### Fatal Errors  
- Directory not found
- Permission denied on base directory
- Invalid argument combinations

### Error Reporting
```python
try:
    # File operation
except (OSError, IOError) as e:
    print(f"Warning: Could not process {file_path}: {e}")
    return False  # Continue with next file
```

## Testing Strategy

### Unit Tests
- Command argument parsing
- Individual method functionality
- Error condition handling

### Integration Tests
- End-to-end CLI testing
- Dry run verification
- ACL handling (when available)

### Test Utilities
- Mock filesystem operations
- Temporary directory creation
- Stat structure mocking

## Extension Points

### Adding New Commands

1. Create new command class:
```python
class NewCommand(BaseCommand):
    @property
    def name(self) -> str:
        return "new-command"
    
    # Implement other abstract methods...
```

2. Register in `registry.py`:
```python
from .new_command import NewCommand

commands = [
    RemapCommand,
    NewCommand,  # Add here
]
```

### Command-Specific Options

Each command configures its own argument parser:

```python
def configure_parser(self, parser: ArgumentParser) -> None:
    parser.add_argument("--custom-option", help="Custom functionality")
```

### Shared Utilities

Common functionality can be added to a `utils` module and imported by commands.

## Security Considerations

### Privilege Requirements
- Requires root privileges to change file ownership
- Should validate input paths to prevent directory traversal
- Dry run mode can be used by non-root users for analysis

### Input Validation
- Path validation to prevent traversal attacks
- UID/GID range validation
- File pattern validation for exclusions

### Safe Defaults
- Dry run encouraged before actual operations
- Conservative error handling
- Clear user feedback about operations