"""Remap command for lxc-utils."""

import os

try:
    import posix1e # "pylibacl" package
except ImportError:
    print("WARNING: pylibacl missing, cannot update ACLs!")
    has_posix1e = False
else:
    has_posix1e = True

from argparse import ArgumentParser, Namespace

from .base import BaseCommand


class RemapCommand(BaseCommand):
    """Command to remap UID/GID ranges in LXC filesystems."""
    
    @property
    def name(self) -> str:
        return "remap"
    
    @property
    def description(self) -> str:
        return "Remap UID/GID ranges in LXC filesystem"
    
    def configure_parser(self, parser: ArgumentParser) -> None:
        """Configure the argument parser for the remap command."""
        parser.add_argument(
            "base_directory",
            help="Base directory path to remap (e.g., /var/lib/lxc/container/rootfs)"
        )
        parser.add_argument(
            "--from-base",
            type=int,
            required=True,
            help="Source UID/GID base range (e.g., 100000)"
        )
        parser.add_argument(
            "--to-base",
            type=int,
            required=True,
            help="Target UID/GID base range (e.g., 50000000)"
        )
        parser.add_argument(
            "--range-size",
            type=int,
            default=65536,
            help="Size of the ID range to remap (default: 65536)"
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Show what would be changed without making modifications"
        )
        parser.add_argument(
            "--verbose",
            action="store_true",
            help="Show detailed output for each file processed"
        )
        parser.add_argument(
            "--exclude",
            action="append",
            help="Exclude paths matching pattern (can be used multiple times)"
        )
        parser.add_argument(
            "--uid-only",
            action="store_true",
            help="Only remap UIDs, leave GIDs unchanged"
        )
        parser.add_argument(
            "--gid-only",
            action="store_true",
            help="Only remap GIDs, leave UIDs unchanged"
        )
    
    def execute(self, args: Namespace) -> int:
        """Execute the remap command."""
        # Validate arguments
        if args.uid_only and args.gid_only:
            print("Error: Cannot specify both --uid-only and --gid-only")
            return 1
        
        if not os.path.exists(args.base_directory):
            print(f"Error: Base directory '{args.base_directory}' does not exist")
            return 1
        
        if not os.path.isdir(args.base_directory):
            print(f"Error: '{args.base_directory}' is not a directory")
            return 1
        
        # Calculate offset
        offset = args.to_base - args.from_base
        
        print(f"Remapping UID/GID ranges in: {args.base_directory}")
        print(f"From base: {args.from_base}")
        print(f"To base: {args.to_base}")
        print(f"Range size: {args.range_size}")
        print(f"Offset: {offset:+d}")
        
        if args.uid_only:
            print("Mode: UID only")
        elif args.gid_only:
            print("Mode: GID only")
        else:
            print("Mode: Both UID and GID")
        
        if args.dry_run:
            print("DRY RUN MODE - No changes will be made")
        
        if args.exclude:
            print(f"Excluding patterns: {', '.join(args.exclude)}")
        
        print()
        
        try:
            files_processed = self._remap_filesystem(
                args.base_directory,
                args.from_base,
                args.range_size,
                offset,
                args.dry_run,
                args.verbose,
                args.exclude or [],
                args.uid_only,
                args.gid_only
            )
            
            print(f"\nCompleted. Processed {files_processed} files/directories.")
            return 0
            
        except PermissionError as e:
            print(f"Error: Permission denied - {e}")
            print("Hint: You may need to run this command as root")
            return 1
        except Exception as e:
            print(f"Error: {e}")
            return 1

    def _remap_filesystem(
        self,
        base_path: str,
        from_base: int,
        range_size: int,
        offset: int,
        dry_run: bool,
        verbose: bool,
        exclude_patterns: list[str],
        uid_only: bool,
        gid_only: bool
    ) -> int:
        """Recursively remap UID/GID in filesystem."""
        files_processed = 0
        seen_inodes: set[tuple[int, int]] = set()
        
        # Walk through all files and directories
        for root, dirs, files in os.walk(base_path):
            # Check if current path should be excluded
            rel_path = os.path.relpath(root, base_path)
            if self._should_exclude(rel_path, exclude_patterns):
                if verbose:
                    print(f"Skipping excluded path: {rel_path}")
                dirs[:] = []  # Don't recurse into subdirectories
                continue
            
            # Process directories
            for dir_name in dirs:
                dir_path = os.path.join(root, dir_name)
                rel_dir_path = os.path.relpath(dir_path, base_path)
                
                if self._should_exclude(rel_dir_path, exclude_patterns):
                    if verbose:
                        print(f"Skipping excluded directory: {rel_dir_path}")
                    continue
                
                if self._remap_file(dir_path, from_base, range_size, offset, dry_run, verbose, uid_only, gid_only, seen_inodes):
                    files_processed += 1
            
            # Process files
            for file_name in files:
                file_path = os.path.join(root, file_name)
                rel_file_path = os.path.relpath(file_path, base_path)
                
                if self._should_exclude(rel_file_path, exclude_patterns):
                    if verbose:
                        print(f"Skipping excluded file: {rel_file_path}")
                    continue
                
                if self._remap_file(file_path, from_base, range_size, offset, dry_run, verbose, uid_only, gid_only, seen_inodes):
                    files_processed += 1
        
        return files_processed
    
    def _should_exclude(self, path: str, exclude_patterns: list[str]) -> bool:
        """Check if path should be excluded based on patterns."""
        import fnmatch
        
        for pattern in exclude_patterns:
            if fnmatch.fnmatch(path, pattern):
                return True
        return False
    
    def _remap_acl(self, path: str, offset: int, acl_type: int) -> None:
        """Shift ACL entries by the given offset."""
        if not has_posix1e:
            return
        
        try:
            acl = posix1e.ACL(file=path, type=acl_type)
            modified = False
            
            for entry in acl:
                tag_type = entry.tag_type
                if tag_type in (posix1e.ACL_USER, posix1e.ACL_GROUP):
                    id_value = entry.qualifier
                    if id_value is not None:
                        new_id = id_value + offset
                        if new_id < 0:
                            new_id = 0
                        entry.qualifier = new_id
                        modified = True
            
            if modified:
                acl.write(path, type=acl_type)
        
        except Exception as e:
            print(f"Warning: Could not update ACL for {path}: {e}")

    def _remap_file(
        self,
        file_path: str,
        from_base: int,
        range_size: int,
        offset: int,
        dry_run: bool,
        verbose: bool,
        uid_only: bool,
        gid_only: bool,
        seen_inodes: set[tuple[int, int]]
    ) -> bool:
        """Remap a single file's UID/GID if it's in the target range."""
        try:
            file_stat = os.lstat(file_path, follow_symlinks=False)

            # Ensure that we haven't already shifted the IDs of
            # this inode.
            if (file_stat.st_dev, file_stat.st_ino) in seen_inodes:
                # Already changed that file.
                return False
            else:
                # Remember inode to avoid shifting again
                seen_inodes.add((file_stat.st_dev, file_stat.st_ino))
                
            current_uid = file_stat.st_uid
            current_gid = file_stat.st_gid
        
            # Check if UID/GID is in the range to be remapped
            uid_in_range = from_base <= current_uid < (from_base + range_size)
            gid_in_range = from_base <= current_gid < (from_base + range_size)
            
            if not uid_in_range and not gid_in_range:
                return False
            
            # Calculate new UID/GID
            new_uid = current_uid + offset if (uid_in_range and not gid_only) else current_uid
            new_gid = current_gid + offset if (gid_in_range and not uid_only) else current_gid
            
            # Only proceed if there's actually a change to make
            if new_uid == current_uid and new_gid == current_gid:
                return False
            
            rel_path = os.path.relpath(file_path, os.getcwd())
            
            if verbose or dry_run:
                uid_change = f"{current_uid} -> {new_uid}" if new_uid != current_uid else str(current_uid)
                gid_change = f"{current_gid} -> {new_gid}" if new_gid != current_gid else str(current_gid)
                action = "Would change" if dry_run else "Changing"
                print(f"{action}: {rel_path} (UID: {uid_change}, GID: {gid_change})")
            
            if not dry_run:
                # Change the UID and GID
                os.lchown(file_path, new_uid, new_gid, follow_symlinks=False)

                # Permissions are not relevant for symlinks on Linux
                if not os.path.islink(file_path):
                    # Restore mode, because (e.g.) setuid may be stripped
                    # by chown.
                    os.chmod(file_path, file_stat.st_mode)
                    # Update ACL.
                    self._remap_acl(file_path, offset, posix1e.ACL_TYPE_ACCESS)
                    if os.path.isdir(file_path):
                        # Directories can also have a "default ACL".
                        self._remap_acl(file_path, offset, posix1e.ACL_TYPE_DEFAULT)

            return True
            
        except (OSError, IOError) as e:
            print(f"Warning: Could not process {file_path}: {e}")
            return False