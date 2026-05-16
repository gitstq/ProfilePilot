"""
Health checker for browser profiles.

Provides functionality to check profile directory sizes, detect corrupted
SQLite databases, identify expired profiles, suggest cache cleanup, and
generate comprehensive health reports.
"""

import json
import os
import sqlite3
import time
from typing import Any, Dict, List, Optional, Tuple

from profilepilot.utils.config import GlobalConfig
from profilepilot.utils.display import Display


class HealthChecker:
    """Performs health checks on browser profiles.

    Checks profile integrity, size, expiration, and cache status.
    Can optionally fix common issues like clearing corrupted cache files.

    Attributes:
        config: GlobalConfig instance for settings.
        display: Display instance for terminal output.
    """

    # Common SQLite database files in browser profiles
    SQLITE_FILES = {
        "chrome": [
            "Default/History",
            "Default/Cookies-journal",
            "Default/Login Data",
            "Default/Web Data",
        ],
        "edge": [
            "Default/History",
            "Default/Cookies-journal",
            "Default/Login Data",
            "Default/Web Data",
        ],
        "firefox": [
            "places.sqlite",
            "cookies.sqlite",
            "permissions.sqlite",
            "favicons.sqlite",
            "formhistory.sqlite",
        ],
        "brave": [
            "Default/History",
            "Default/Cookies-journal",
            "Default/Login Data",
            "Default/Web Data",
        ],
    }

    # Common cache directories
    CACHE_DIRS = {
        "chrome": ["Default/Cache", "Default/Code Cache", "Default/Service Worker/CacheStorage"],
        "edge": ["Default/Cache", "Default/Code Cache", "Default/Service Worker/CacheStorage"],
        "firefox": ["cache2", "thumbnails"],
        "brave": ["Default/Cache", "Default/Code Cache", "Default/Service Worker/CacheStorage"],
    }

    def __init__(self, config: Optional[GlobalConfig] = None, display: Optional[Display] = None):
        """Initialize HealthChecker.

        Args:
            config: Optional GlobalConfig instance.
            display: Optional Display instance.
        """
        self.config = config or GlobalConfig()
        self.display = display or Display()

    def _get_dir_size(self, path: str) -> int:
        """Calculate total size of a directory recursively.

        Args:
            path: Path to the directory.

        Returns:
            Total size in bytes.
        """
        total = 0
        try:
            for dirpath, _, filenames in os.walk(path):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    try:
                        total += os.path.getsize(filepath)
                    except (OSError, IOError):
                        pass
        except (OSError, IOError):
            pass
        return total

    def _get_modified_time(self, path: str) -> float:
        """Get the last modified time of a path.

        Args:
            path: Path to the file or directory.

        Returns:
            Last modified time as Unix timestamp, or 0 if unavailable.
        """
        try:
            return os.path.getmtime(path)
        except (OSError, IOError):
            return 0.0

    def check_profile_size(self, profile_name: str) -> Dict[str, Any]:
        """Check the size of a profile and its subdirectories.

        Args:
            profile_name: Name of the profile to check.

        Returns:
            Dictionary with size information.
        """
        profile_dir = self.config.get_profile_dir(profile_name)
        if not os.path.exists(profile_dir):
            return {"error": f"Profile '{profile_name}' does not exist."}

        total_size = 0
        subdirs = {}

        try:
            for entry in os.listdir(profile_dir):
                entry_path = os.path.join(profile_dir, entry)
                if os.path.isdir(entry_path):
                    size = self._get_dir_size(entry_path)
                    subdirs[entry] = size
                    total_size += size
                elif os.path.isfile(entry_path):
                    try:
                        size = os.path.getsize(entry_path)
                        subdirs[entry] = size
                        total_size += size
                    except (OSError, IOError):
                        pass
        except (OSError, IOError):
            pass

        return {
            "name": profile_name,
            "total_size": total_size,
            "subdirectories": subdirs,
        }

    def check_sqlite_integrity(self, db_path: str) -> Dict[str, Any]:
        """Check the integrity of a SQLite database file.

        Args:
            db_path: Path to the SQLite database file.

        Returns:
            Dictionary with integrity check results.
        """
        result = {
            "path": db_path,
            "exists": os.path.exists(db_path),
            "size": 0,
            "integrity_ok": False,
            "error": None,
        }

        if not result["exists"]:
            return result

        # Skip directories
        if os.path.isdir(db_path):
            result["error"] = "Path is a directory"
            return result

        try:
            result["size"] = os.path.getsize(db_path)
        except (OSError, IOError):
            pass

        # Skip empty files (not valid SQLite)
        if result["size"] == 0:
            result["error"] = "Empty file"
            return result

        # Check for minimum valid SQLite header
        try:
            with open(db_path, "rb") as f:
                header = f.read(16)
            if len(header) < 16 or not header.startswith(b"SQLite format 3\x00"):
                result["error"] = "Invalid SQLite header"
                return result
        except (IOError, OSError) as e:
            result["error"] = f"Cannot read file: {e}"
            return result

        # Run integrity check
        try:
            conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
            cursor = conn.cursor()
            cursor.execute("PRAGMA integrity_check(1)")
            row = cursor.fetchone()
            conn.close()

            if row and row[0] == "ok":
                result["integrity_ok"] = True
            else:
                result["error"] = row[0] if row else "Unknown integrity error"
        except sqlite3.Error as e:
            result["error"] = str(e)

        return result

    def check_profile_integrity(self, profile_name: str) -> Dict[str, Any]:
        """Check the integrity of all SQLite databases in a profile.

        Args:
            profile_name: Name of the profile to check.

        Returns:
            Dictionary with integrity results for all databases.
        """
        profile_dir = self.config.get_profile_dir(profile_name)
        if not os.path.exists(profile_dir):
            return {"error": f"Profile '{profile_name}' does not exist."}

        # Load metadata to get browser type
        meta_path = os.path.join(profile_dir, "profilepilot_meta.json")
        browser = "chrome"
        if os.path.exists(meta_path):
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    meta = json.load(f)
                browser = meta.get("browser", "chrome")
            except (json.JSONDecodeError, IOError):
                pass

        db_files = self.SQLITE_FILES.get(browser, [])
        results = []
        corrupted = 0
        total_checked = 0

        for db_file in db_files:
            db_path = os.path.join(profile_dir, db_file)
            check = self.check_sqlite_integrity(db_path)
            results.append(check)
            total_checked += 1
            # Only count as corrupted if the file exists, has content, but fails integrity
            if check["exists"] and not check["integrity_ok"] and check["size"] > 0:
                corrupted += 1

        return {
            "name": profile_name,
            "browser": browser,
            "total_databases": total_checked,
            "corrupted": corrupted,
            "healthy": total_checked - corrupted,
            "results": results,
        }

    def check_profile_expiration(
        self, profile_name: str, expiration_days: Optional[int] = None
    ) -> Dict[str, Any]:
        """Check if a profile has expired based on last used time.

        Args:
            profile_name: Name of the profile to check.
            expiration_days: Days after which a profile is expired.
                            Uses config value if None.

        Returns:
            Dictionary with expiration status.
        """
        if expiration_days is None:
            expiration_days = self.config.get_expiration_days()

        profile_dir = self.config.get_profile_dir(profile_name)
        if not os.path.exists(profile_dir):
            return {"error": f"Profile '{profile_name}' does not exist."}

        # Check last_used from metadata
        meta_path = os.path.join(profile_dir, "profilepilot_meta.json")
        last_used = 0.0
        created_at = 0.0

        if os.path.exists(meta_path):
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    meta = json.load(f)
                last_used = meta.get("last_used", 0.0)
                created_at = meta.get("created_at", 0.0)
            except (json.JSONDecodeError, IOError):
                pass

        # Fall back to filesystem modification time
        if not last_used:
            last_used = self._get_modified_time(profile_dir)
        if not created_at:
            try:
                import stat
                st = os.stat(profile_dir)
                created_at = getattr(st, "st_birthtime", st.st_mtime)
            except (OSError, AttributeError):
                created_at = self._get_modified_time(profile_dir)

        now = time.time()
        reference_time = last_used if last_used else created_at
        days_since = (now - reference_time) / 86400

        return {
            "name": profile_name,
            "last_used": last_used,
            "created_at": created_at,
            "days_since_activity": int(days_since),
            "expiration_days": expiration_days,
            "expired": days_since > expiration_days,
        }

    def get_cache_size(self, profile_name: str) -> Dict[str, Any]:
        """Calculate the cache size for a profile.

        Args:
            profile_name: Name of the profile.

        Returns:
            Dictionary with cache size information.
        """
        profile_dir = self.config.get_profile_dir(profile_name)
        if not os.path.exists(profile_dir):
            return {"error": f"Profile '{profile_name}' does not exist."}

        # Load metadata to get browser type
        meta_path = os.path.join(profile_dir, "profilepilot_meta.json")
        browser = "chrome"
        if os.path.exists(meta_path):
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    meta = json.load(f)
                browser = meta.get("browser", "chrome")
            except (json.JSONDecodeError, IOError):
                pass

        cache_dirs = self.CACHE_DIRS.get(browser, [])
        total_cache = 0
        cache_details = {}

        for cache_dir in cache_dirs:
            full_path = os.path.join(profile_dir, cache_dir)
            if os.path.exists(full_path):
                size = self._get_dir_size(full_path)
                cache_details[cache_dir] = size
                total_cache += size

        return {
            "name": profile_name,
            "browser": browser,
            "total_cache_size": total_cache,
            "cache_directories": cache_details,
        }

    def cleanup_cache(self, profile_name: str, dry_run: bool = False) -> Dict[str, Any]:
        """Clean up cache files for a profile.

        Args:
            profile_name: Name of the profile.
            dry_run: If True, only report what would be deleted.

        Returns:
            Dictionary with cleanup results.
        """
        cache_info = self.get_cache_size(profile_name)
        if "error" in cache_info:
            return cache_info

        profile_dir = self.config.get_profile_dir(profile_name)
        freed_bytes = 0
        cleaned_dirs = []

        for cache_dir, size in cache_info["cache_directories"].items():
            full_path = os.path.join(profile_dir, cache_dir)
            if os.path.exists(full_path) and size > 0:
                if not dry_run:
                    try:
                        import shutil
                        shutil.rmtree(full_path)
                        os.makedirs(full_path, exist_ok=True)
                    except (OSError, IOError):
                        continue
                freed_bytes += size
                cleaned_dirs.append(cache_dir)

        return {
            "name": profile_name,
            "dry_run": dry_run,
            "freed_bytes": freed_bytes,
            "cleaned_directories": cleaned_dirs,
        }

    def run_full_check(
        self,
        profile_name: Optional[str] = None,
        expiration_days: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Run a comprehensive health check on one or all profiles.

        Args:
            profile_name: Optional specific profile to check. Checks all if None.
            expiration_days: Days after which a profile is expired.

        Returns:
            Dictionary with comprehensive health report.
        """
        storage_dir = self.config.get_storage_dir()
        if not os.path.exists(storage_dir):
            return {
                "total_profiles": 0,
                "healthy": 0,
                "issues": 0,
                "details": [],
                "summary": "No profiles found.",
            }

        profiles = []
        if profile_name:
            if os.path.isdir(self.config.get_profile_dir(profile_name)):
                profiles = [profile_name]
            else:
                return {
                    "total_profiles": 0,
                    "healthy": 0,
                    "issues": 0,
                    "details": [],
                    "summary": f"Profile '{profile_name}' does not exist.",
                }
        else:
            for entry in os.listdir(storage_dir):
                if os.path.isdir(os.path.join(storage_dir, entry)):
                    profiles.append(entry)

        results = []
        healthy_count = 0
        issue_count = 0
        total_size = 0
        total_cache = 0

        for pname in profiles:
            profile_result = {
                "name": pname,
                "healthy": True,
                "issues": [],
            }

            # Check size
            size_info = self.check_profile_size(pname)
            if "error" not in size_info:
                total_size += size_info["total_size"]
                profile_result["size"] = size_info["total_size"]

            # Check integrity
            integrity = self.check_profile_integrity(pname)
            if "error" not in integrity:
                if integrity["corrupted"] > 0:
                    profile_result["healthy"] = False
                    profile_result["issues"].append(
                        f"{integrity['corrupted']} corrupted database(s)"
                    )
                    issue_count += 1
                profile_result["integrity"] = integrity

            # Check expiration
            expiration = self.check_profile_expiration(pname, expiration_days)
            if "error" not in expiration:
                if expiration["expired"]:
                    profile_result["healthy"] = False
                    profile_result["issues"].append(
                        f"Expired ({expiration['days_since_activity']} days inactive)"
                    )
                    issue_count += 1
                profile_result["expiration"] = expiration

            # Check cache
            cache = self.get_cache_size(pname)
            if "error" not in cache:
                total_cache += cache["total_cache_size"]
                profile_result["cache_size"] = cache["total_cache_size"]

            if profile_result["healthy"]:
                healthy_count += 1

            results.append(profile_result)

        return {
            "total_profiles": len(profiles),
            "healthy": healthy_count,
            "issues": issue_count,
            "total_size": total_size,
            "total_cache": total_cache,
            "details": results,
            "summary": (
                f"{healthy_count}/{len(profiles)} profiles healthy, "
                f"{issue_count} issue(s) found, "
                f"total size: {self.display.format_size(total_size)}, "
                f"cache: {self.display.format_size(total_cache)}"
            ),
        }

    def fix_profile(self, profile_name: str) -> Dict[str, Any]:
        """Attempt to fix common issues with a profile.

        Clears corrupted cache files and attempts to repair damaged databases.

        Args:
            profile_name: Name of the profile to fix.

        Returns:
            Dictionary with fix results.
        """
        profile_dir = self.config.get_profile_dir(profile_name)
        if not os.path.exists(profile_dir):
            return {"error": f"Profile '{profile_name}' does not exist."}

        fixes_applied = []

        # Fix 1: Clear cache
        cache_cleanup = self.cleanup_cache(profile_name, dry_run=False)
        if cache_cleanup.get("freed_bytes", 0) > 0:
            fixes_applied.append(
                f"Cleared cache ({self.display.format_size(cache_cleanup['freed_bytes'])})"
            )

        # Fix 2: Remove corrupted lock files
        lock_files = ["lock", ".parentlock", "parent.lock"]
        for lock_file in lock_files:
            lock_path = os.path.join(profile_dir, lock_file)
            if os.path.exists(lock_path):
                try:
                    os.remove(lock_path)
                    fixes_applied.append(f"Removed stale lock file: {lock_file}")
                except (OSError, IOError):
                    pass

        # Fix 3: Remove zero-byte database files
        meta_path = os.path.join(profile_dir, "profilepilot_meta.json")
        browser = "chrome"
        if os.path.exists(meta_path):
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    meta = json.load(f)
                browser = meta.get("browser", "chrome")
            except (json.JSONDecodeError, IOError):
                pass

        db_files = self.SQLITE_FILES.get(browser, [])
        for db_file in db_files:
            db_path = os.path.join(profile_dir, db_file)
            if os.path.exists(db_path):
                try:
                    if os.path.getsize(db_path) == 0:
                        os.remove(db_path)
                        fixes_applied.append(f"Removed zero-byte database: {db_file}")
                except (OSError, IOError):
                    pass

        return {
            "name": profile_name,
            "fixes_applied": fixes_applied,
            "fixes_count": len(fixes_applied),
        }
