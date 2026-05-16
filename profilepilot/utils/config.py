"""
Global configuration management for ProfilePilot.

Handles loading, saving, and accessing global application settings
including storage paths, default browser, and expiration policies.
"""

import json
import os
import platform
from typing import Any, Dict, Optional


# Default configuration values
DEFAULT_CONFIG = {
    "version": "1.0.0",
    "storage_dir": "",
    "default_browser": "chrome",
    "expiration_days": 90,
    "max_profiles": 100,
    "auto_fingerprint": False,
    "cleanup_on_exit": False,
    "log_level": "INFO",
}


class GlobalConfig:
    """Manages global ProfilePilot configuration.

    Provides methods to load, save, and access configuration settings.
    Configuration is stored as a JSON file in the user's home directory.

    Attributes:
        config_dir: Directory where configuration files are stored.
        config_path: Full path to the configuration JSON file.
        data: Dictionary holding current configuration values.
    """

    def __init__(self, config_path: Optional[str] = None):
        """Initialize GlobalConfig with optional custom config path.

        Args:
            config_path: Optional path to a custom configuration file.
                         If None, uses the default location.
        """
        if config_path:
            self.config_path = config_path
            self.config_dir = os.path.dirname(config_path)
        else:
            self.config_dir = self._get_default_config_dir()
            self.config_path = os.path.join(self.config_dir, "config.json")
        self.data: Dict[str, Any] = {}
        self._ensure_config_dir()

    def _get_default_config_dir(self) -> str:
        """Get the default configuration directory based on the OS.

        Returns:
            Path to the default configuration directory.
        """
        system = platform.system()
        if system == "Windows":
            base = os.environ.get("APPDATA", os.path.expanduser("~"))
            return os.path.join(base, "ProfilePilot")
        elif system == "Darwin":
            return os.path.expanduser("~/Library/Application Support/ProfilePilot")
        else:
            return os.path.expanduser("~/.config/profilepilot")

    def _ensure_config_dir(self) -> None:
        """Ensure the configuration directory exists."""
        os.makedirs(self.config_dir, exist_ok=True)

    def _get_default_storage_dir(self) -> str:
        """Get the default storage directory for browser profiles.

        Returns:
            Path to the default storage directory.
        """
        system = platform.system()
        if system == "Windows":
            base = os.environ.get("LOCALAPPDATA", os.path.expanduser("~"))
            return os.path.join(base, "ProfilePilot", "profiles")
        elif system == "Darwin":
            return os.path.expanduser("~/Library/Application Support/ProfilePilot/profiles")
        else:
            return os.path.expanduser("~/.local/share/profilepilot/profiles")

    def load(self) -> Dict[str, Any]:
        """Load configuration from disk.

        If no configuration file exists, returns defaults and saves them.

        Returns:
            Dictionary containing the loaded configuration.
        """
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    self.data = json.load(f)
                # Merge with defaults to ensure all keys exist
                for key, value in DEFAULT_CONFIG.items():
                    if key not in self.data:
                        self.data[key] = value
                return self.data
            except (json.JSONDecodeError, IOError) as e:
                self.data = dict(DEFAULT_CONFIG)
                self.data["storage_dir"] = self._get_default_storage_dir()
                self.save()
                return self.data
        else:
            self.data = dict(DEFAULT_CONFIG)
            self.data["storage_dir"] = self._get_default_storage_dir()
            self.save()
            return self.data

    def save(self) -> None:
        """Save current configuration to disk."""
        self._ensure_config_dir()
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except IOError as e:
            raise RuntimeError(f"Failed to save configuration: {e}")

    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value.

        Args:
            key: Configuration key to retrieve.
            default: Default value if key is not found.

        Returns:
            The configuration value, or default if not found.
        """
        return self.data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Set a configuration value.

        Args:
            key: Configuration key to set.
            value: Value to assign to the key.
        """
        self.data[key] = value

    def get_storage_dir(self) -> str:
        """Get the storage directory path for browser profiles.

        Returns:
            Absolute path to the storage directory.
        """
        storage = self.data.get("storage_dir", "")
        if not storage:
            storage = self._get_default_storage_dir()
            self.data["storage_dir"] = storage
        return os.path.abspath(storage)

    def get_profile_dir(self, profile_name: str) -> str:
        """Get the directory path for a specific profile.

        Args:
            profile_name: Name of the profile.

        Returns:
            Absolute path to the profile directory.
        """
        return os.path.join(self.get_storage_dir(), profile_name)

    def get_expiration_days(self) -> int:
        """Get the configured expiration days for profiles.

        Returns:
            Number of days after which a profile is considered expired.
        """
        return int(self.data.get("expiration_days", 90))

    def get_default_browser(self) -> str:
        """Get the configured default browser.

        Returns:
            Name of the default browser (chrome, edge, firefox, or brave).
        """
        return self.data.get("default_browser", "chrome")

    def is_initialized(self) -> bool:
        """Check if ProfilePilot has been initialized.

        Returns:
            True if configuration exists and storage directory is set.
        """
        if not os.path.exists(self.config_path):
            return False
        storage = self.data.get("storage_dir", "")
        return bool(storage)
