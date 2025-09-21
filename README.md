# LXC Utils

A collection of utilities to simplify the management and administration of Linux Containers (LXC). This project aims to provide a robust set of tools for tasks that go beyond the standard LXC command-line interface, such as container migration, filesystem manipulation, and configuration management.

## Overview

Managing a fleet of LXC containers can present challenges, especially when dealing with tasks like migrating containers between hosts or adjusting their ID mapping configurations. While the first utility in this set focuses on filesystem ID remapping, the overall purpose of this repository is to build a suite of tools to help automate and streamline these complex administrative tasks.

**Key Features:**
- 🔄 Remap UID/GID ranges with configurable offsets

## Installation

```bash
pip install lxc-utils
```

### Dependencies

- **Required**: Python 3.13+
- **Optional**: `pylibacl` for ACL support

To install with ACL support:
```bash
# On Ubuntu/Debian
sudo apt-get install libacl1-dev
pip install lxc-utils pylibacl

# Or with Poetry
poetry add pylibacl
```

## Usage

## Quick Reference

### Most Common Commands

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

## Examples

See [examples](docs/examples.md) for detailed scenarios.

## Documentation

- 📖 **[Full Documentation](docs/README.md)** - Complete documentation index
- 🔧 **[API Reference](docs/api.md)** - Using as a Python library  
- ⚙️ **[Technical Details](docs/technical.md)** - Architecture and internals
- 🤝 **[Contributing](docs/contributing.md)** - How to contribute

## Development

This project uses Poetry for dependency management.

```bash
# Install dependencies
poetry install

# Run tests
poetry run pytest

# Build package
poetry build
```

## Contributing

Contributions are welcome.  See [contributin.md](docs/contributing.md) for details.

## License

MIT - see [LICENSE](LICENSE) file for details.

## Support

- 🐛 **Issues**: [GitHub Issues](https://github.com/dgalbraith/lxc-utils/issues)
- 📖 **Documentation**: See `docs/` directory
- 💬 **Discussions**: [GitHub Discussions](https://github.com/dgalbraith/lxc-utils/discussions)