"""
Browser profile manager - core logic for creating, deleting, cloning,
listing, and launching browser profiles.

Supports Chrome, Edge, Firefox, and Brave browsers with automatic detection
of installed browsers on the system.
"""

import json
import os
import platform
import shutil
import subprocess
import sys
import time
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from profilepilot.utils.config import GlobalConfig
from profilepilot.utils.display import Display


# Browser definitions with executable names and profile launch flags
BROWSERS = {
    "chrome": {
        "name": "Google Chrome",
        "executables": {
            "Windows": ["chrome.exe"],
            "Darwin": ["Google Chrome"],
            "Linux": ["google-chrome", "google-chrome-stable", "chromium-browser", "chromium"],
        },
        "profile_flag": "--profile-directory=",
        "profile_dir_names": ["Default", "Profile 1", "Profile 2"],
    },
    "edge": {
        "name": "Microsoft Edge",
        "executables": {
            "Windows": ["msedge.exe"],
            "Darwin": ["Microsoft Edge"],
            "Linux": ["microsoft-edge", "microsoft-edge-stable"],
        },
        "profile_flag": "--profile-directory=",
        "profile_dir_names": ["Default", "Profile 1", "Profile 2"],
    },
    "firefox": {
        "name": "Mozilla Firefox",
        "executables": {
            "Windows": ["firefox.exe"],
            "Darwin": ["Firefox"],
            "Linux": ["firefox", "firefox-esr"],
        },
        "profile_flag": "-P",
        "profile_dir_names": ["default-release", "default"],
    },
    "brave": {
        "name": "Brave Browser",
        "executables": {
            "Windows": ["brave.exe"],
            "Darwin": ["Brave Browser"],
            "Linux": ["brave-browser", "brave-browser-stable"],
        },
        "profile_flag": "--profile-directory=",
        "profile_dir_names": ["Default", "Profile 1", "Profile 2"],
    },
}


class ProfileManager:
    """Manages browser profiles for multiple browser types.

    Handles creating, deleting, cloning, listing, and launching browser
    profiles. Automatically detects installed browsers and manages
    profile directories with metadata.

    Attributes:
        config: GlobalConfig instance for settings.
        display: Display instance for terminal output.
    """

    def __init__(self, config: Optional[GlobalConfig] = None, display: Optional[Display] = None):
        """Initialize ProfileManager.

        Args:
            config: Optional GlobalConfig instance. Creates a new one if None.
            display: Optional Display instance. Creates a new one if None.
        """
        self.config = config or GlobalConfig()
        self.display = display or Display()
        self.system = platform.system()
        self._detected_browsers: Optional[Dict[str, str]] = None

    def _get_metadata_path(self, profile_name: str) -> str:
        """Get the path to a profile's metadata file.

        Args:
            profile_name: Name of the profile.

        Returns:
            Path to the metadata JSON file.
        """
        return os.path.join(self.config.get_profile_dir(profile_name), "profilepilot_meta.json")

    def _load_metadata(self, profile_name: str) -> Dict[str, Any]:
        """Load metadata for a profile.

        Args:
            profile_name: Name of the profile.

        Returns:
            Dictionary containing profile metadata.
        """
        meta_path = self._get_metadata_path(profile_name)
        if os.path.exists(meta_path):
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
        return {}

    def _save_metadata(self, profile_name: str, metadata: Dict[str, Any]) -> None:
        """Save metadata for a profile.

        Args:
            profile_name: Name of the profile.
            metadata: Dictionary of metadata to save.
        """
        profile_dir = self.config.get_profile_dir(profile_name)
        os.makedirs(profile_dir, exist_ok=True)
        meta_path = self._get_metadata_path(profile_name)
        try:
            with open(meta_path, "w", encoding="utf-8") as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
        except IOError as e:
            raise RuntimeError(f"Failed to save metadata for '{profile_name}': {e}")

    def _get_dir_size(self, path: str) -> int:
        """Calculate the total size of a directory.

        Args:
            path: Path to the directory.

        Returns:
            Total size in bytes.
        """
        total_size = 0
        try:
            for dirpath, dirnames, filenames in os.walk(path):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    try:
                        total_size += os.path.getsize(filepath)
                    except (OSError, IOError):
                        pass
        except (OSError, IOError):
            pass
        return total_size

    def _get_creation_time(self, path: str) -> float:
        """Get the creation time of a directory.

        Args:
            path: Path to the directory.

        Returns:
            Creation time as Unix timestamp.
        """
        try:
            if self.system == "Windows":
                return os.path.getctime(path)
            else:
                stat = os.stat(path)
                try:
                    return stat.st_birthtime
                except AttributeError:
                    return stat.st_mtime
        except (OSError, IOError):
            return 0.0

    def _get_modified_time(self, path: str) -> float:
        """Get the last modified time of a directory.

        Args:
            path: Path to the directory.

        Returns:
            Last modified time as Unix timestamp.
        """
        try:
            return os.path.getmtime(path)
        except (OSError, IOError):
            return 0.0

    def detect_browsers(self) -> Dict[str, str]:
        """Detect installed browsers on the system.

        Searches for browser executables in the system PATH and common
        installation directories.

        Returns:
            Dictionary mapping browser type to executable path.
        """
        if self._detected_browsers is not None:
            return self._detected_browsers

        detected = {}
        system = self.system
        path_dirs = os.environ.get("PATH", "").split(os.pathsep)

        for browser_type, browser_info in BROWSERS.items():
            exe_names = browser_info["executables"].get(system, [])
            for exe_name in exe_names:
                # Check PATH
                for path_dir in path_dirs:
                    exe_path = os.path.join(path_dir, exe_name)
                    if os.path.isfile(exe_path):
                        detected[browser_type] = exe_path
                        break
                if browser_type in detected:
                    break

                # Check common installation directories
                common_paths = self._get_common_browser_paths(browser_type, system)
                for common_path in common_paths:
                    if os.path.isfile(common_path):
                        detected[browser_type] = common_path
                        break
                if browser_type in detected:
                    break

        self._detected_browsers = detected
        return detected

    def _get_common_browser_paths(self, browser_type: str, system: str) -> List[str]:
        """Get common installation paths for a browser.

        Args:
            browser_type: Type of browser (chrome, edge, firefox, brave).
            system: Operating system name.

        Returns:
            List of possible executable paths.
        """
        paths = []
        if system == "Windows":
            program_files = os.environ.get("PROGRAMFILES", r"C:\Program Files")
            program_files_x86 = os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")
            local_appdata = os.environ.get("LOCALAPPDATA", "")

            if browser_type == "chrome":
                paths = [
                    os.path.join(program_files, "Google", "Chrome", "Application", "chrome.exe"),
                    os.path.join(program_files_x86, "Google", "Chrome", "Application", "chrome.exe"),
                ]
            elif browser_type == "edge":
                paths = [
                    os.path.join(program_files, "Microsoft", "Edge", "Application", "msedge.exe"),
                    os.path.join(program_files_x86, "Microsoft", "Edge", "Application", "msedge.exe"),
                ]
            elif browser_type == "firefox":
                paths = [
                    os.path.join(program_files, "Mozilla Firefox", "firefox.exe"),
                    os.path.join(program_files_x86, "Mozilla Firefox", "firefox.exe"),
                ]
            elif browser_type == "brave":
                paths = [
                    os.path.join(program_files, "BraveSoftware", "Brave-Browser", "Application", "brave.exe"),
                    os.path.join(program_files_x86, "BraveSoftware", "Brave-Browser", "Application", "brave.exe"),
                    os.path.join(local_appdata, "BraveSoftware", "Brave-Browser", "Application", "brave.exe"),
                ]
        elif system == "Darwin":
            if browser_type == "chrome":
                paths = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
            elif browser_type == "edge":
                paths = ["/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
            elif browser_type == "firefox":
                paths = ["/Applications/Firefox.app/Contents/MacOS/firefox"]
            elif browser_type == "brave":
                paths = ["/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"]
        else:
            if browser_type == "chrome":
                paths = [
                    "/usr/bin/google-chrome",
                    "/usr/bin/google-chrome-stable",
                    "/usr/bin/chromium-browser",
                    "/usr/bin/chromium",
                    "/snap/bin/chromium",
                ]
            elif browser_type == "edge":
                paths = [
                    "/usr/bin/microsoft-edge",
                    "/usr/bin/microsoft-edge-stable",
                ]
            elif browser_type == "firefox":
                paths = [
                    "/usr/bin/firefox",
                    "/usr/bin/firefox-esr",
                    "/snap/bin/firefox",
                ]
            elif browser_type == "brave":
                paths = [
                    "/usr/bin/brave-browser",
                    "/usr/bin/brave-browser-stable",
                    "/snap/bin/brave-browser",
                ]
        return paths

    def create_profile(
        self,
        name: str,
        browser: str = "chrome",
        fingerprint: bool = False,
    ) -> Dict[str, Any]:
        """Create a new browser profile.

        Creates an isolated profile directory with metadata, including
        optional fingerprint generation.

        Args:
            name: Name for the new profile.
            browser: Browser type (chrome, edge, firefox, brave).
            fingerprint: Whether to generate a fingerprint for this profile.

        Returns:
            Dictionary with profile information.

        Raises:
            ValueError: If profile name is invalid or already exists.
            RuntimeError: If browser type is not supported.
        """
        browser = browser.lower()
        if browser not in BROWSERS:
            raise ValueError(
                f"Unsupported browser '{browser}'. "
                f"Supported: {', '.join(BROWSERS.keys())}"
            )

        # Validate profile name
        if not name or not name.strip():
            raise ValueError("Profile name cannot be empty.")
        name = name.strip()
        if any(c in name for c in r'\/:*?"<>|'):
            raise ValueError("Profile name contains invalid characters.")

        profile_dir = self.config.get_profile_dir(name)
        if os.path.exists(profile_dir):
            raise ValueError(f"Profile '{name}' already exists.")

        # Create profile directory structure
        os.makedirs(profile_dir, exist_ok=True)

        # Create browser-specific subdirectories
        if browser in ("chrome", "edge", "brave"):
            subdirs = [
                "Default",
                "Default/Cache",
                "Default/Code Cache",
                "Default/Cookies",
                "Default/Extensions",
                "Default/Local Storage",
                "Default/Session Storage",
            ]
        else:
            subdirs = [
                "cache2",
                "cookies",
                "extensions",
                "storage",
                "bookmarkbackups",
            ]

        for subdir in subdirs:
            os.makedirs(os.path.join(profile_dir, subdir), exist_ok=True)

        # Create placeholder files
        if browser in ("chrome", "edge", "brave"):
            # Preferences file
            prefs = {
                "profile": {
                    "name": name,
                    "content_settings": {},
                    "default_content_setting_values": {},
                },
                "browser": {
                    "enabled_labs_experiments": [],
                    "check_default_browser": False,
                },
            }
            with open(os.path.join(profile_dir, "Default", "Preferences"), "w", encoding="utf-8") as f:
                json.dump(prefs, f, indent=2)

            # Secure Preferences
            with open(os.path.join(profile_dir, "Default", "Secure Preferences"), "w", encoding="utf-8") as f:
                json.dump({"os_crypt": {"encrypted_key": ""}}, f, indent=2)

            # Bookmarks
            bookmarks = {
                "roots": {
                    "bookmark_bar": {"children": [], "name": "Bookmarks bar"},
                    "other": {"children": [], "name": "Other bookmarks"},
                    "synced": {"children": [], "name": "Mobile bookmarks"},
                },
            }
            with open(os.path.join(profile_dir, "Default", "Bookmarks"), "w", encoding="utf-8") as f:
                json.dump(bookmarks, f, indent=2)
        else:
            # Firefox profiles.ini
            profiles_ini = (
                f"[Profile0]\n"
                f"Name={name}\n"
                f"IsRelative=1\n"
                f"Path={name}\n"
                f"Default=1\n\n"
                f"[General]\n"
                f"StartWithLastProfile=1\n"
                f"Version=2\n"
            )
            with open(os.path.join(profile_dir, "profiles.ini"), "w", encoding="utf-8") as f:
                f.write(profiles_ini)

            # Firefox places.sqlite placeholder
            open(os.path.join(profile_dir, "places.sqlite"), "w").close()

        # Save metadata
        metadata = {
            "name": name,
            "browser": browser,
            "created_at": time.time(),
            "last_used": None,
            "launch_count": 0,
            "fingerprint_enabled": fingerprint,
            "fingerprint_data": None,
        }

        if fingerprint:
            from profilepilot.core.fingerprint import FingerprintGenerator
            gen = FingerprintGenerator()
            metadata["fingerprint_data"] = gen.generate()
            fp_path = os.path.join(profile_dir, "fingerprint.json")
            with open(fp_path, "w", encoding="utf-8") as f:
                json.dump(metadata["fingerprint_data"], f, indent=2, ensure_ascii=False)

        self._save_metadata(name, metadata)

        return {
            "name": name,
            "browser": browser,
            "path": profile_dir,
            "created_at": metadata["created_at"],
            "fingerprint": fingerprint,
        }

    def delete_profile(self, name: str, force: bool = False) -> bool:
        """Delete a browser profile.

        Removes the profile directory and all its contents. Requires
        confirmation unless force is True.

        Args:
            name: Name of the profile to delete.
            force: Skip confirmation prompt if True.

        Returns:
            True if profile was deleted successfully.

        Raises:
            ValueError: If profile does not exist.
        """
        profile_dir = self.config.get_profile_dir(name)
        if not os.path.exists(profile_dir):
            raise ValueError(f"Profile '{name}' does not exist.")

        if not force:
            if not self.display.confirm(
                f"Are you sure you want to delete profile '{name}'?", default=False
            ):
                self.display.print_info("Deletion cancelled.")
                return False

        try:
            shutil.rmtree(profile_dir)
            return True
        except (OSError, IOError) as e:
            raise RuntimeError(f"Failed to delete profile '{name}': {e}")

    def clone_profile(self, source: str, destination: str) -> Dict[str, Any]:
        """Clone an existing browser profile.

        Creates a complete copy of the source profile including all data
        and metadata.

        Args:
            source: Name of the source profile to clone.
            destination: Name for the new cloned profile.

        Returns:
            Dictionary with cloned profile information.

        Raises:
            ValueError: If source does not exist or destination already exists.
        """
        source_dir = self.config.get_profile_dir(source)
        dest_dir = self.config.get_profile_dir(destination)

        if not os.path.exists(source_dir):
            raise ValueError(f"Source profile '{source}' does not exist.")
        if os.path.exists(dest_dir):
            raise ValueError(f"Destination profile '{destination}' already exists.")

        try:
            shutil.copytree(source_dir, dest_dir)
        except (OSError, IOError) as e:
            raise RuntimeError(f"Failed to clone profile: {e}")

        # Update metadata for the cloned profile
        metadata = self._load_metadata(destination)
        metadata["name"] = destination
        metadata["created_at"] = time.time()
        metadata["last_used"] = None
        metadata["launch_count"] = 0
        metadata["cloned_from"] = source
        self._save_metadata(destination, metadata)

        return {
            "name": destination,
            "browser": metadata.get("browser", "chrome"),
            "path": dest_dir,
            "created_at": metadata["created_at"],
            "cloned_from": source,
        }

    def list_profiles(
        self,
        browser: Optional[str] = None,
        sort_by: str = "name",
        sort_desc: bool = False,
    ) -> List[Dict[str, Any]]:
        """List all managed browser profiles.

        Args:
            browser: Optional browser type filter.
            sort_by: Field to sort by (name, created_at, size, browser).
            sort_desc: Sort in descending order if True.

        Returns:
            List of profile information dictionaries.
        """
        storage_dir = self.config.get_storage_dir()
        profiles = []

        if not os.path.exists(storage_dir):
            return profiles

        for entry in os.listdir(storage_dir):
            profile_dir = os.path.join(storage_dir, entry)
            if not os.path.isdir(profile_dir):
                continue

            metadata = self._load_metadata(entry)
            size = self._get_dir_size(profile_dir)
            created = metadata.get("created_at", self._get_creation_time(profile_dir))
            modified = self._get_modified_time(profile_dir)

            profile_info = {
                "name": entry,
                "browser": metadata.get("browser", "unknown"),
                "size": size,
                "created_at": created,
                "last_used": metadata.get("last_used"),
                "modified_at": modified,
                "launch_count": metadata.get("launch_count", 0),
                "fingerprint": metadata.get("fingerprint_enabled", False),
                "path": profile_dir,
            }

            if browser and profile_info["browser"].lower() != browser.lower():
                continue

            profiles.append(profile_info)

        # Sort profiles
        reverse = sort_desc
        if sort_by == "name":
            profiles.sort(key=lambda p: p["name"].lower(), reverse=reverse)
        elif sort_by == "created_at":
            profiles.sort(key=lambda p: p["created_at"] or 0, reverse=reverse)
        elif sort_by == "size":
            profiles.sort(key=lambda p: p["size"], reverse=reverse)
        elif sort_by == "browser":
            profiles.sort(key=lambda p: p["browser"].lower(), reverse=reverse)
        elif sort_by == "last_used":
            profiles.sort(key=lambda p: p["last_used"] or 0, reverse=reverse)

        return profiles

    def get_profile(self, name: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific profile.

        Args:
            name: Name of the profile.

        Returns:
            Profile information dictionary, or None if not found.
        """
        profile_dir = self.config.get_profile_dir(name)
        if not os.path.exists(profile_dir):
            return None

        metadata = self._load_metadata(name)
        size = self._get_dir_size(profile_dir)

        return {
            "name": name,
            "browser": metadata.get("browser", "unknown"),
            "size": size,
            "created_at": metadata.get("created_at", self._get_creation_time(profile_dir)),
            "last_used": metadata.get("last_used"),
            "launch_count": metadata.get("launch_count", 0),
            "fingerprint": metadata.get("fingerprint_enabled", False),
            "fingerprint_data": metadata.get("fingerprint_data"),
            "path": profile_dir,
        }

    def launch_profile(self, name: str, url: Optional[str] = None) -> bool:
        """Launch a browser profile.

        Starts the associated browser with the profile's directory.
        Updates last_used and launch_count metadata.

        Args:
            name: Name of the profile to launch.
            url: Optional URL to open in the profile.

        Returns:
            True if browser was launched successfully.

        Raises:
            ValueError: If profile does not exist.
            RuntimeError: If browser executable is not found.
        """
        profile = self.get_profile(name)
        if not profile:
            raise ValueError(f"Profile '{name}' does not exist.")

        browser_type = profile["browser"]
        detected = self.detect_browsers()

        if browser_type not in detected:
            raise RuntimeError(
                f"Browser '{BROWSERS[browser_type]['name']}' is not installed or not found."
            )

        exe_path = detected[browser_type]
        profile_dir = profile["path"]
        browser_info = BROWSERS[browser_type]

        cmd = [exe_path]

        if browser_type == "firefox":
            # Firefox uses -P flag for profile name and needs a separate -no-remote
            # We create a custom profiles.ini pointing to our directory
            cmd.extend(["-P", name, "-no-remote"])
        else:
            # Chromium-based browsers use --profile-directory flag
            cmd.append(f"{browser_info['profile_flag']}{name}")
            cmd.append(f"--user-data-dir={profile_dir}")

        if url:
            cmd.append(url)

        try:
            # Launch browser as a detached process
            if self.system == "Windows":
                subprocess.Popen(
                    cmd,
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    stdin=subprocess.DEVNULL,
                )
            else:
                subprocess.Popen(
                    cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    stdin=subprocess.DEVNULL,
                    start_new_session=True,
                )
        except (OSError, subprocess.SubprocessError) as e:
            raise RuntimeError(f"Failed to launch browser: {e}")

        # Update metadata
        metadata = self._load_metadata(name)
        metadata["last_used"] = time.time()
        metadata["launch_count"] = metadata.get("launch_count", 0) + 1
        self._save_metadata(name, metadata)

        return True

    def batch_create(
        self,
        count: int,
        browser: str = "chrome",
        prefix: str = "profile",
        fingerprint: bool = False,
    ) -> List[Dict[str, Any]]:
        """Create multiple browser profiles at once.

        Args:
            count: Number of profiles to create.
            browser: Browser type for all profiles.
            prefix: Name prefix for profiles (e.g., "profile" -> "profile_1", "profile_2").
            fingerprint: Whether to generate fingerprints for profiles.

        Returns:
            List of created profile information dictionaries.
        """
        results = []
        for i in range(1, count + 1):
            name = f"{prefix}_{i}"
            try:
                profile = self.create_profile(name, browser=browser, fingerprint=fingerprint)
                results.append(profile)
                self.display.print_success(f"Created profile '{name}' ({i}/{count})")
            except (ValueError, RuntimeError) as e:
                self.display.print_error(f"Failed to create '{name}': {e}")
        return results

    def batch_delete(self, names: List[str], force: bool = False) -> Tuple[int, int]:
        """Delete multiple profiles at once.

        Args:
            names: List of profile names to delete.
            force: Skip confirmation prompts if True.

        Returns:
            Tuple of (successful_count, failed_count).
        """
        success = 0
        failed = 0
        for name in names:
            try:
                if self.delete_profile(name, force=force):
                    success += 1
                    self.display.print_success(f"Deleted profile '{name}'")
                else:
                    failed += 1
            except (ValueError, RuntimeError) as e:
                self.display.print_error(f"Failed to delete '{name}': {e}")
                failed += 1
        return success, failed

    def batch_launch(self, names: List[str], url: Optional[str] = None) -> Tuple[int, int]:
        """Launch multiple profiles at once.

        Args:
            names: List of profile names to launch.
            url: Optional URL to open in each profile.

        Returns:
            Tuple of (successful_count, failed_count).
        """
        success = 0
        failed = 0
        for name in names:
            try:
                if self.launch_profile(name, url=url):
                    success += 1
                    self.display.print_success(f"Launched profile '{name}'")
            except (ValueError, RuntimeError) as e:
                self.display.print_error(f"Failed to launch '{name}': {e}")
                failed += 1
        return success, failed

    def profile_exists(self, name: str) -> bool:
        """Check if a profile exists.

        Args:
            name: Name of the profile to check.

        Returns:
            True if the profile exists.
        """
        return os.path.isdir(self.config.get_profile_dir(name))

    def get_profile_count(self, browser: Optional[str] = None) -> int:
        """Get the total number of profiles.

        Args:
            browser: Optional browser type filter.

        Returns:
            Number of profiles.
        """
        return len(self.list_profiles(browser=browser))
