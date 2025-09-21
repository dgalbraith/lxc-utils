# Documentation Index

Welcome to the LXC Utils documentation!

## Quick Start

- **[README](../README.md)** - Main project overview and basic usage
- **[Examples](examples.md)** - Detailed usage examples for common scenarios

## User Documentation

- **[Examples](examples.md)** - Common use cases and detailed examples
- **[Command Reference](command-reference.md)** - Complete command reference and options
- **[Installation Guide](../README.md#installation)** - Installation instructions

## Developer Documentation

- **[API Documentation](api.md)** - Using lxc-utils as a Python library
- **[Technical Documentation](technical.md)** - Architecture and internals
- **[Contributing Guide](contributing.md)** - How to contribute to the project

## Project Information

- **[Changelog](../CHANGELOG.md)** - Release history and changes
- **[License](../LICENSE)** - MIT license terms

## External Resources

- **[GitHub Repository](https://github.com/dgalbraith/lxc-utils)** - Source code and issues
- **[PyPI Package](https://pypi.org/project/lxc-utils/)** - Package information

## Quick Reference

### Most Common Command
```bash
# Dry run to preview changes
lxc-utils remap /var/lib/lxc/container/rootfs --from-base 100000 --to-base 50000000 --dry-run

# Perform actual remapping
lxc-utils remap /var/lib/lxc/container/rootfs --from-base 100000 --to-base 50000000
```

### Getting Help
```bash
# General help
lxc-utils --help

# Command-specific help
lxc-utils remap --help
```

## Documentation Structure

```
docs/
├── README.md           # This file
├── examples.md         # Usage examples
├── api.md             # API documentation
├── technical.md       # Technical details
└── contributing.md    # Contributing guide

# Project root
├── README.md          # Main project documentation
├── CHANGELOG.md       # Release history
└── LICENSE            # License file
```