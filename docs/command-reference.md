# Command Reference

Complete reference for all `lxc-utils` commands and options.

## remap

Remap UID/GID ranges in LXC filesystem hierarchies.

### Syntax

```bash
lxc-utils remap [OPTIONS] BASE_DIRECTORY
```

### Arguments

| Argument | Description | Required |
|----------|-------------|----------|
| `BASE_DIRECTORY` | Path to container rootfs to remap | ✅ Yes |

### Options

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| `--from-base` | | int | | Source UID/GID base range |
| `--to-base` | | int | | Target UID/GID base range |
| `--range-size` | | int | 65536 | Size of ID range to remap |
| `--dry-run` | | flag | false | Preview changes without executing |
| `--verbose` | `-v` | flag | false | Show detailed file-by-file output |
| `--exclude` | | string | | Exclude pattern (repeatable) |
| `--uid-only` | | flag | false | Only remap UIDs, preserve GIDs |
| `--gid-only` | | flag | false | Only remap GIDs, preserve UIDs |
| `--help` | `-h` | flag | | Show command help |

### Examples

```bash
# Basic remapping
lxc-utils remap /var/lib/lxc/container/rootfs --from-base 100000 --to-base 50000000

# Dry run with exclusions
lxc-utils remap /path/to/rootfs --from-base 0 --to-base 100000 --dry-run --exclude "var/log/*"

# UID-only remapping
lxc-utils remap /path/to/rootfs --from-base 100000 --to-base 200000 --uid-only
```

### Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Invalid arguments or permission error |
| 2 | Directory not found |
| 3 | Remapping operation failed |

### Notes

- Requires appropriate permissions (usually root) to modify file ownership
- Hard links are tracked to maintain filesystem integrity
- ACL support requires `pylibacl` package
- Use `--dry-run` to preview changes before execution
- Exclusion patterns support shell-style wildcards

## Global Options

| Option | Description |
|--------|-------------|
| `--help` | Show general help and available commands |
| `--version` | Show version information |

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `LXC_UTILS_VERBOSE` | Enable verbose output | false |
| `LXC_UTILS_DRY_RUN` | Enable dry-run mode | false |

*Note: Command-line options override environment variables.*