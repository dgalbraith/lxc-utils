# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2025-09-21

### Added
- Initial release of lxc-utils
- `remap` command for UID/GID range remapping in LXC filesystems
- Comprehensive command-line interface with argparse
- Dry-run mode for safe operation preview
- Hard link detection and handling
- POSIX ACL support (optional, requires pylibacl)
- Pattern-based file exclusion support
- Selective UID-only or GID-only remapping
- Verbose output mode
- Symlink-safe operations
- Permission preservation after chown operations
- Comprehensive test suite
- Full documentation including examples and API reference

### Features
- **Safe Operations**: Dry-run mode and comprehensive validation
- **Performance**: Efficient filesystem traversal with hard link detection
- **Flexibility**: Configurable ranges, exclusions, and selective remapping
- **Robustness**: Error handling and recovery for individual file failures
- **Extensible**: Command pattern architecture for easy extension

### Dependencies
- Python 3.13+
- Optional: pylibacl for POSIX ACL support

[Unreleased]: https://github.com/dgalbraith/lxc-utils/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/dgalbraith/lxc-utils/releases/tag/v0.1.0