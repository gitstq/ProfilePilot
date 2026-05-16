"""
Statistics analyzer for browser profiles.

Provides aggregate statistics including total profile count, browser type
distribution, total disk usage, recent activity, and usage frequency rankings.
"""

import os
import time
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple

from profilepilot.utils.config import GlobalConfig
from profilepilot.utils.display import Display


class StatsAnalyzer:
    """Analyzes and reports statistics about managed browser profiles.

    Aggregates data from all profiles to provide insights about usage patterns,
    disk consumption, and browser distribution.

    Attributes:
        config: GlobalConfig instance for settings.
        display: Display instance for terminal output.
    """

    def __init__(self, config: Optional[GlobalConfig] = None, display: Optional[Display] = None):
        """Initialize StatsAnalyzer.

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

    def _load_metadata(self, profile_dir: str) -> Dict[str, Any]:
        """Load metadata from a profile directory.

        Args:
            profile_dir: Path to the profile directory.

        Returns:
            Dictionary containing profile metadata.
        """
        meta_path = os.path.join(profile_dir, "profilepilot_meta.json")
        if os.path.exists(meta_path):
            try:
                import json
                with open(meta_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError, ImportError):
                pass
        return {}

    def get_total_count(self) -> int:
        """Get the total number of managed profiles.

        Returns:
            Total profile count.
        """
        storage_dir = self.config.get_storage_dir()
        if not os.path.exists(storage_dir):
            return 0
        count = 0
        for entry in os.listdir(storage_dir):
            if os.path.isdir(os.path.join(storage_dir, entry)):
                count += 1
        return count

    def get_browser_distribution(self) -> Dict[str, int]:
        """Get the distribution of profiles by browser type.

        Returns:
            Dictionary mapping browser type to profile count.
        """
        storage_dir = self.config.get_storage_dir()
        distribution: Dict[str, int] = {}

        if not os.path.exists(storage_dir):
            return distribution

        for entry in os.listdir(storage_dir):
            profile_dir = os.path.join(storage_dir, entry)
            if not os.path.isdir(profile_dir):
                continue
            meta = self._load_metadata(profile_dir)
            browser = meta.get("browser", "unknown")
            distribution[browser] = distribution.get(browser, 0) + 1

        return distribution

    def get_total_disk_usage(self) -> int:
        """Get the total disk usage of all profiles.

        Returns:
            Total disk usage in bytes.
        """
        storage_dir = self.config.get_storage_dir()
        if not os.path.exists(storage_dir):
            return 0
        return self._get_dir_size(storage_dir)

    def get_per_browser_disk_usage(self) -> Dict[str, int]:
        """Get disk usage broken down by browser type.

        Returns:
            Dictionary mapping browser type to total size in bytes.
        """
        storage_dir = self.config.get_storage_dir()
        usage: Dict[str, int] = {}

        if not os.path.exists(storage_dir):
            return usage

        for entry in os.listdir(storage_dir):
            profile_dir = os.path.join(storage_dir, entry)
            if not os.path.isdir(profile_dir):
                continue
            meta = self._load_metadata(profile_dir)
            browser = meta.get("browser", "unknown")
            size = self._get_dir_size(profile_dir)
            usage[browser] = usage.get(browser, 0) + size

        return usage

    def get_recent_profiles(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get the most recently used profiles.

        Args:
            limit: Maximum number of profiles to return.

        Returns:
            List of profile info dictionaries sorted by last used time.
        """
        storage_dir = self.config.get_storage_dir()
        profiles = []

        if not os.path.exists(storage_dir):
            return profiles

        for entry in os.listdir(storage_dir):
            profile_dir = os.path.join(storage_dir, entry)
            if not os.path.isdir(profile_dir):
                continue

            meta = self._load_metadata(profile_dir)
            last_used = meta.get("last_used", 0.0)
            created_at = meta.get("created_at", 0.0)

            # Fall back to filesystem mtime
            if not last_used:
                try:
                    last_used = os.path.getmtime(profile_dir)
                except (OSError, IOError):
                    last_used = 0.0

            profiles.append({
                "name": entry,
                "browser": meta.get("browser", "unknown"),
                "last_used": last_used,
                "created_at": created_at,
                "launch_count": meta.get("launch_count", 0),
                "size": self._get_dir_size(profile_dir),
            })

        profiles.sort(key=lambda p: p["last_used"], reverse=True)
        return profiles[:limit]

    def get_usage_ranking(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get profiles ranked by usage frequency (launch count).

        Args:
            limit: Maximum number of profiles to return.

        Returns:
            List of profile info dictionaries sorted by launch count.
        """
        storage_dir = self.config.get_storage_dir()
        profiles = []

        if not os.path.exists(storage_dir):
            return profiles

        for entry in os.listdir(storage_dir):
            profile_dir = os.path.join(storage_dir, entry)
            if not os.path.isdir(profile_dir):
                continue

            meta = self._load_metadata(profile_dir)
            profiles.append({
                "name": entry,
                "browser": meta.get("browser", "unknown"),
                "launch_count": meta.get("launch_count", 0),
                "last_used": meta.get("last_used", 0.0),
                "size": self._get_dir_size(profile_dir),
            })

        profiles.sort(key=lambda p: p["launch_count"], reverse=True)
        return profiles[:limit]

    def get_largest_profiles(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get profiles sorted by size (largest first).

        Args:
            limit: Maximum number of profiles to return.

        Returns:
            List of profile info dictionaries sorted by size.
        """
        storage_dir = self.config.get_storage_dir()
        profiles = []

        if not os.path.exists(storage_dir):
            return profiles

        for entry in os.listdir(storage_dir):
            profile_dir = os.path.join(storage_dir, entry)
            if not os.path.isdir(profile_dir):
                continue

            meta = self._load_metadata(profile_dir)
            size = self._get_dir_size(profile_dir)
            profiles.append({
                "name": entry,
                "browser": meta.get("browser", "unknown"),
                "size": size,
                "launch_count": meta.get("launch_count", 0),
                "last_used": meta.get("last_used", 0.0),
            })

        profiles.sort(key=lambda p: p["size"], reverse=True)
        return profiles[:limit]

    def get_full_stats(self) -> Dict[str, Any]:
        """Get a comprehensive statistics report.

        Returns:
            Dictionary containing all statistics.
        """
        total_count = self.get_total_count()
        browser_dist = self.get_browser_distribution()
        total_size = self.get_total_disk_usage()
        per_browser_size = self.get_per_browser_disk_usage()
        recent = self.get_recent_profiles(limit=5)
        ranking = self.get_usage_ranking(limit=5)
        largest = self.get_largest_profiles(limit=5)

        # Calculate average profile size
        avg_size = total_size / total_count if total_count > 0 else 0

        # Calculate total launch count
        total_launches = sum(p.get("launch_count", 0) for p in ranking)

        return {
            "total_profiles": total_count,
            "browser_distribution": browser_dist,
            "total_disk_usage": total_size,
            "per_browser_disk_usage": per_browser_size,
            "average_profile_size": avg_size,
            "total_launches": total_launches,
            "recent_profiles": recent,
            "usage_ranking": ranking,
            "largest_profiles": largest,
        }
