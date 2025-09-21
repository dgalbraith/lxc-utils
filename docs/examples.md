# Examples

Detailed examples for common LXC UID/GID remapping scenarios.

## Common Scenarios

### Scenario 1: Migrating Between Proxmox Hosts

When moving containers between Proxmox hosts with different ID mappings:

```bash
# Source host uses range 100000-165535
# Target host uses range 50000000-50065535

# 1. First, do a dry run to check what will change
lxc-utils remap /var/lib/lxc/mycontainer/rootfs \
  --from-base 100000 --to-base 50000000 --dry-run --verbose

# 2. If satisfied, perform the actual remapping
lxc-utils remap /var/lib/lxc/mycontainer/rootfs \
  --from-base 100000 --to-base 50000000
```

### Scenario 2: Converting Privileged to Unprivileged Container

Converting a privileged container (root=0) to unprivileged (root=100000):

```bash
# Map system IDs (0-65535) to unprivileged range (100000-165535)
lxc-utils remap /var/lib/lxc/privileged-container/rootfs \
  --from-base 0 --to-base 100000 --range-size 65536
```

### Scenario 3: Custom Application ID Ranges

Some applications use specific UID ranges that need careful mapping:

```bash
# Application uses UIDs 1000-2000, map to 101000-102000
lxc-utils remap /var/lib/lxc/app-container/rootfs \
  --from-base 1000 --to-base 101000 --range-size 1001
```

### Scenario 4: Selective Remapping with Exclusions

Remap while preserving certain directories:

```bash
# Remap but skip logs, temp files, and cache directories
lxc-utils remap /var/lib/lxc/mycontainer/rootfs \
  --from-base 100000 --to-base 50000000 \
  --exclude "var/log/*" \
  --exclude "tmp/*" \
  --exclude "var/cache/*" \
  --exclude "*.log" \
  --verbose
```

### Scenario 5: UID-Only Remapping

When you need to change user IDs but keep group IDs unchanged:

```bash
# Change UIDs for user namespace but preserve system groups
lxc-utils remap /var/lib/lxc/mycontainer/rootfs \
  --from-base 100000 --to-base 50000000 --uid-only
```

### Scenario 6: Large Filesystem with Progress

For very large container filesystems:

```bash
# Use verbose mode to see progress
lxc-utils remap /var/lib/lxc/large-container/rootfs \
  --from-base 100000 --to-base 50000000 --verbose \
  | tee remap-progress.log
```

## Advanced Examples

### Pre-Migration Validation

Before performing a remap, validate your ranges:

```bash
# Check current ID usage in container
find /var/lib/lxc/mycontainer/rootfs -exec stat -c "%u %g %n" {} \; \
  | awk '$1 >= 100000 && $1 < 165536 { count++ } END { print "Files to remap:", count+0 }'

# Dry run with detailed output to file
lxc-utils remap /var/lib/lxc/mycontainer/rootfs \
  --from-base 100000 --to-base 50000000 --dry-run --verbose \
  > proposed-changes.txt
```

### Batch Processing Multiple Containers

```bash
#!/bin/bash
# Script to remap multiple containers

containers=("web-server" "database" "cache")
from_base=100000
to_base=50000000

for container in "${containers[@]}"; do
    echo "Processing container: $container"
    
    # Dry run first
    if lxc-utils remap "/var/lib/lxc/$container/rootfs" \
       --from-base $from_base --to-base $to_base --dry-run; then
        
        # If dry run succeeds, do actual remap
        echo "Performing remap for $container"
        lxc-utils remap "/var/lib/lxc/$container/rootfs" \
          --from-base $from_base --to-base $to_base \
          --exclude "var/log/*" --exclude "tmp/*"
    else
        echo "Dry run failed for $container, skipping"
    fi
done
```

### Rollback Strategy

While lxc-utils doesn't have built-in rollback, you can prepare for it:

```bash
# Before remapping, create a mapping record
echo "Remapping from $from_base to $to_base on $(date)" >> remap-history.log

# Calculate reverse mapping for potential rollback
reverse_from=$to_base
reverse_to=$from_base

# If you need to rollback:
# lxc-utils remap /var/lib/lxc/mycontainer/rootfs \
#   --from-base $reverse_from --to-base $reverse_to
```

## Troubleshooting

### Permission Errors

```bash
# Run as root for system containers
sudo lxc-utils remap /var/lib/lxc/mycontainer/rootfs \
  --from-base 100000 --to-base 50000000

# Or use sudo with specific capabilities
sudo -u root lxc-utils remap ...
```

### ACL Warnings

If you see ACL warnings but don't need ACL support:

```bash
# Install pylibacl to eliminate warnings
pip install pylibacl

# Or ignore ACL updates (they'll be skipped automatically)
```

### Large Directory Performance

For containers with millions of files:

```bash
# Use ionice to reduce I/O impact
ionice -c 3 lxc-utils remap /var/lib/lxc/mycontainer/rootfs \
  --from-base 100000 --to-base 50000000
```

## Verification

After remapping, verify the changes:

```bash
# Check that old IDs are gone
find /var/lib/lxc/mycontainer/rootfs -uid +100000 -uid -165536 | wc -l

# Check that new IDs are present
find /var/lib/lxc/mycontainer/rootfs -uid +50000000 -uid -50065536 | wc -l

# Verify container still starts
lxc-start -n mycontainer
lxc-attach -n mycontainer -- id
```