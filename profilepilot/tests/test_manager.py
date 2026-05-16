"""
Unit tests for ProfilePilot core modules.

Tests cover profile management (create, delete, clone, list),
fingerprint generation, health checking, and statistics analysis.
"""

import json
import os
import shutil
import sys
import tempfile
import time
import unittest
from typing import Any, Dict

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from profilepilot.utils.config import GlobalConfig
from profilepilot.utils.display import Display
from profilepilot.utils.export import Exporter
from profilepilot.core.manager import ProfileManager
from profilepilot.core.fingerprint import FingerprintGenerator
from profilepilot.core.health import HealthChecker
from profilepilot.core.stats import StatsAnalyzer


class TestGlobalConfig(unittest.TestCase):
    """Tests for GlobalConfig class."""

    def setUp(self):
        """Set up a temporary config for testing."""
        self.temp_dir = tempfile.mkdtemp()
        self.config_path = os.path.join(self.temp_dir, "test_config.json")
        self.config = GlobalConfig(config_path=self.config_path)

    def tearDown(self):
        """Clean up temporary files."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_load_creates_default(self):
        """Test that loading creates default config if none exists."""
        data = self.config.load()
        self.assertIn("version", data)
        self.assertIn("default_browser", data)
        self.assertEqual(data["default_browser"], "chrome")

    def test_save_and_load(self):
        """Test saving and loading configuration."""
        self.config.load()
        self.config.set("test_key", "test_value")
        self.config.save()

        config2 = GlobalConfig(config_path=self.config_path)
        data = config2.load()
        self.assertEqual(data.get("test_key"), "test_value")

    def test_get_set(self):
        """Test get and set methods."""
        self.config.load()
        self.config.set("custom_browser", "firefox")
        self.assertEqual(self.config.get("custom_browser"), "firefox")
        self.assertEqual(self.config.get("nonexistent", "default"), "default")

    def test_storage_dir(self):
        """Test storage directory path generation."""
        self.config.load()
        storage = self.config.get_storage_dir()
        self.assertTrue(os.path.isabs(storage))

    def test_profile_dir(self):
        """Test profile directory path generation."""
        self.config.load()
        profile_dir = self.config.get_profile_dir("test_profile")
        self.assertIn("test_profile", profile_dir)
        self.assertTrue(os.path.isabs(profile_dir))

    def test_is_initialized(self):
        """Test initialization check."""
        self.assertFalse(self.config.is_initialized())
        self.config.load()
        self.assertTrue(self.config.is_initialized())


class TestDisplay(unittest.TestCase):
    """Tests for Display class."""

    def setUp(self):
        """Set up Display instance for testing."""
        self.display = Display(no_color=True)

    def test_format_size(self):
        """Test size formatting."""
        self.assertEqual(self.display.format_size(0), "0 B")
        self.assertEqual(self.display.format_size(512), "512 B")
        self.assertEqual(self.display.format_size(1024), "1.0 KB")
        self.assertEqual(self.display.format_size(1048576), "1.0 MB")
        self.assertEqual(self.display.format_size(1073741824), "1.0 GB")

    def test_format_timestamp(self):
        """Test timestamp formatting."""
        result = self.display.format_timestamp(0)
        self.assertEqual(result, "N/A")
        result = self.display.format_timestamp(1700000000)
        self.assertNotEqual(result, "N/A")

    def test_table_empty(self):
        """Test table rendering with empty data."""
        result = self.display.table([], [])
        self.assertEqual(result, "")

    def test_table_with_data(self):
        """Test table rendering with data."""
        headers = ["Name", "Value"]
        rows = [["test", "123"]]
        result = self.display.table(headers, rows)
        self.assertIn("Name", result)
        self.assertIn("test", result)

    def test_progress_bar(self):
        """Test progress bar rendering."""
        result = self.display.progress_bar(5, 10)
        self.assertIn("50.0%", result)

    def test_progress_bar_complete(self):
        """Test progress bar at 100%."""
        result = self.display.progress_bar(10, 10)
        self.assertIn("100.0%", result)

    def test_progress_bar_zero_total(self):
        """Test progress bar with zero total."""
        result = self.display.progress_bar(0, 0)
        self.assertIn("100.0%", result)

    def test_browser_icon(self):
        """Test browser icon generation."""
        self.assertIn("[C]", self.display.browser_icon("chrome"))
        self.assertIn("[E]", self.display.browser_icon("edge"))
        self.assertIn("[F]", self.display.browser_icon("firefox"))
        self.assertIn("[B]", self.display.browser_icon("brave"))
        self.assertIn("[?]", self.display.browser_icon("unknown"))

    def test_status_indicators(self):
        """Test status indicator methods."""
        self.assertIn("OK", self.display.status_ok())
        self.assertIn("FAIL", self.display.status_fail())
        self.assertIn("WARN", self.display.status_warn())
        self.assertIn("INFO", self.display.status_info())

    def test_header(self):
        """Test header generation."""
        result = self.display.header("Test Header")
        self.assertIn("Test Header", result)

    def test_separator(self):
        """Test separator generation."""
        result = self.display.separator("-", 20)
        self.assertEqual(len(result), 20)


class TestProfileManager(unittest.TestCase):
    """Tests for ProfileManager class."""

    def setUp(self):
        """Set up temporary environment for testing."""
        self.temp_dir = tempfile.mkdtemp()
        self.config = GlobalConfig()
        self.config.data = {
            "version": "1.0.0",
            "storage_dir": os.path.join(self.temp_dir, "profiles"),
            "default_browser": "chrome",
            "expiration_days": 90,
        }
        self.display = Display(no_color=True)
        self.manager = ProfileManager(config=self.config, display=self.display)
        os.makedirs(self.config.get_storage_dir(), exist_ok=True)

    def tearDown(self):
        """Clean up temporary files."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_create_profile_chrome(self):
        """Test creating a Chrome profile."""
        result = self.manager.create_profile("test_chrome", browser="chrome")
        self.assertEqual(result["name"], "test_chrome")
        self.assertEqual(result["browser"], "chrome")
        self.assertTrue(os.path.exists(result["path"]))
        self.assertTrue(os.path.exists(os.path.join(result["path"], "Default")))

    def test_create_profile_firefox(self):
        """Test creating a Firefox profile."""
        result = self.manager.create_profile("test_firefox", browser="firefox")
        self.assertEqual(result["name"], "test_firefox")
        self.assertEqual(result["browser"], "firefox")
        self.assertTrue(os.path.exists(os.path.join(result["path"], "profiles.ini")))

    def test_create_profile_with_fingerprint(self):
        """Test creating a profile with fingerprint generation."""
        result = self.manager.create_profile(
            "test_fp", browser="chrome", fingerprint=True
        )
        self.assertTrue(result["fingerprint"])
        fp_path = os.path.join(result["path"], "fingerprint.json")
        self.assertTrue(os.path.exists(fp_path))

    def test_create_duplicate_profile(self):
        """Test that creating a duplicate profile raises an error."""
        self.manager.create_profile("duplicate", browser="chrome")
        with self.assertRaises(ValueError):
            self.manager.create_profile("duplicate", browser="chrome")

    def test_create_invalid_name(self):
        """Test that invalid profile names are rejected."""
        with self.assertRaises(ValueError):
            self.manager.create_profile("", browser="chrome")
        with self.assertRaises(ValueError):
            self.manager.create_profile("test/name", browser="chrome")

    def test_create_unsupported_browser(self):
        """Test that unsupported browser types are rejected."""
        with self.assertRaises(ValueError):
            self.manager.create_profile("test", browser="safari")

    def test_delete_profile(self):
        """Test deleting a profile."""
        self.manager.create_profile("to_delete", browser="chrome")
        result = self.manager.delete_profile("to_delete", force=True)
        self.assertTrue(result)
        self.assertFalse(os.path.exists(self.config.get_profile_dir("to_delete")))

    def test_delete_nonexistent_profile(self):
        """Test deleting a nonexistent profile."""
        with self.assertRaises(ValueError):
            self.manager.delete_profile("nonexistent", force=True)

    def test_clone_profile(self):
        """Test cloning a profile."""
        self.manager.create_profile("source", browser="chrome")
        result = self.manager.clone_profile("source", "destination")
        self.assertEqual(result["name"], "destination")
        self.assertEqual(result["cloned_from"], "source")
        self.assertTrue(os.path.exists(result["path"]))

    def test_clone_nonexistent_profile(self):
        """Test cloning a nonexistent profile."""
        with self.assertRaises(ValueError):
            self.manager.clone_profile("nonexistent", "dest")

    def test_list_profiles(self):
        """Test listing profiles."""
        self.manager.create_profile("profile1", browser="chrome")
        self.manager.create_profile("profile2", browser="firefox")
        profiles = self.manager.list_profiles()
        self.assertEqual(len(profiles), 2)

    def test_list_profiles_filter_browser(self):
        """Test listing profiles with browser filter."""
        self.manager.create_profile("chrome1", browser="chrome")
        self.manager.create_profile("firefox1", browser="firefox")
        profiles = self.manager.list_profiles(browser="chrome")
        self.assertEqual(len(profiles), 1)
        self.assertEqual(profiles[0]["browser"], "chrome")

    def test_list_profiles_sort(self):
        """Test listing profiles with sorting."""
        self.manager.create_profile("z_profile", browser="chrome")
        self.manager.create_profile("a_profile", browser="chrome")
        profiles = self.manager.list_profiles(sort_by="name")
        self.assertEqual(profiles[0]["name"], "a_profile")

    def test_get_profile(self):
        """Test getting a specific profile."""
        self.manager.create_profile("test_get", browser="chrome")
        profile = self.manager.get_profile("test_get")
        self.assertIsNotNone(profile)
        self.assertEqual(profile["name"], "test_get")

    def test_get_nonexistent_profile(self):
        """Test getting a nonexistent profile."""
        profile = self.manager.get_profile("nonexistent")
        self.assertIsNone(profile)

    def test_profile_exists(self):
        """Test profile existence check."""
        self.assertFalse(self.manager.profile_exists("nonexistent"))
        self.manager.create_profile("exists", browser="chrome")
        self.assertTrue(self.manager.profile_exists("exists"))

    def test_get_profile_count(self):
        """Test profile count."""
        self.assertEqual(self.manager.get_profile_count(), 0)
        self.manager.create_profile("p1", browser="chrome")
        self.manager.create_profile("p2", browser="firefox")
        self.assertEqual(self.manager.get_profile_count(), 2)

    def test_batch_create(self):
        """Test batch profile creation."""
        results = self.manager.batch_create(3, browser="chrome", prefix="batch")
        self.assertEqual(len(results), 3)

    def test_batch_delete(self):
        """Test batch profile deletion."""
        self.manager.create_profile("bd1", browser="chrome")
        self.manager.create_profile("bd2", browser="chrome")
        success, failed = self.manager.batch_delete(["bd1", "bd2"], force=True)
        self.assertEqual(success, 2)
        self.assertEqual(failed, 0)

    def test_metadata_persistence(self):
        """Test that metadata is saved and loaded correctly."""
        self.manager.create_profile("meta_test", browser="chrome")
        profile = self.manager.get_profile("meta_test")
        self.assertIsNotNone(profile)
        self.assertEqual(profile["browser"], "chrome")
        self.assertIsNotNone(profile["created_at"])


class TestFingerprintGenerator(unittest.TestCase):
    """Tests for FingerprintGenerator class."""

    def setUp(self):
        """Set up generator for testing."""
        self.gen = FingerprintGenerator(seed=42)

    def test_generate_basic(self):
        """Test basic fingerprint generation."""
        fp = self.gen.generate()
        self.assertIn("user_agent", fp)
        self.assertIn("platform", fp)
        self.assertIn("screen", fp)
        self.assertIn("timezone", fp)
        self.assertIn("language", fp)
        self.assertIn("webgl", fp)
        self.assertIn("canvas", fp)
        self.assertIn("fonts", fp)
        self.assertIn("hardware", fp)

    def test_generate_with_browser_type(self):
        """Test fingerprint generation with specific browser type."""
        fp = self.gen.generate(browser_type="chrome")
        self.assertIn("Chrome", fp["user_agent"])

        fp = self.gen.generate(browser_type="firefox")
        self.assertIn("Firefox", fp["user_agent"])

    def test_screen_resolution(self):
        """Test that screen resolution is valid."""
        fp = self.gen.generate()
        self.assertGreater(fp["screen"]["width"], 0)
        self.assertGreater(fp["screen"]["height"], 0)
        self.assertGreaterEqual(fp["screen"]["width"], fp["screen"]["avail_width"])

    def test_webgl_fields(self):
        """Test WebGL fingerprint fields."""
        fp = self.gen.generate()
        self.assertIn("vendor", fp["webgl"])
        self.assertIn("renderer", fp["webgl"])
        self.assertTrue(len(fp["webgl"]["vendor"]) > 0)
        self.assertTrue(len(fp["webgl"]["renderer"]) > 0)

    def test_canvas_fingerprint(self):
        """Test Canvas fingerprint generation."""
        fp = self.gen.generate()
        self.assertIn("seed", fp["canvas"])
        self.assertIn("hash", fp["canvas"])
        self.assertEqual(len(fp["canvas"]["hash"]), 16)

    def test_hardware_fields(self):
        """Test hardware fingerprint fields."""
        fp = self.gen.generate()
        self.assertIn("concurrency", fp["hardware"])
        self.assertIn("device_memory", fp["hardware"])
        self.assertIn(fp["hardware"]["concurrency"], [2, 4, 6, 8, 10, 12, 16, 20, 24, 32])
        self.assertIn(fp["hardware"]["device_memory"], [2, 4, 8, 16, 32])

    def test_font_list_not_empty(self):
        """Test that font list is not empty."""
        fp = self.gen.generate()
        self.assertTrue(len(fp["fonts"]) > 0)

    def test_timezone_offset(self):
        """Test timezone offset generation."""
        fp = self.gen.generate()
        self.assertIsInstance(fp["timezone_offset"], int)

    def test_generate_for_profile(self):
        """Test generating fingerprint for a specific profile."""
        temp_dir = tempfile.mkdtemp()
        try:
            fp = self.gen.generate_for_profile("test", temp_dir)
            self.assertIn("user_agent", fp)
            fp_path = os.path.join(temp_dir, "fingerprint.json")
            self.assertTrue(os.path.exists(fp_path))
            with open(fp_path, "r") as f:
                loaded = json.load(f)
            self.assertEqual(loaded["user_agent"], fp["user_agent"])
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    def test_load_fingerprint(self):
        """Test loading an existing fingerprint."""
        temp_dir = tempfile.mkdtemp()
        try:
            # Create a fingerprint file
            fp_data = {"user_agent": "test-agent", "platform": "Win32"}
            with open(os.path.join(temp_dir, "fingerprint.json"), "w") as f:
                json.dump(fp_data, f)

            loaded = self.gen.load_fingerprint(temp_dir)
            self.assertIsNotNone(loaded)
            self.assertEqual(loaded["user_agent"], "test-agent")
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    def test_load_fingerprint_missing(self):
        """Test loading a missing fingerprint returns None."""
        temp_dir = tempfile.mkdtemp()
        try:
            loaded = self.gen.load_fingerprint(temp_dir)
            self.assertIsNone(loaded)
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    def test_generate_preset(self):
        """Test generating a fingerprint preset."""
        preset = self.gen.generate_preset("test_preset")
        self.assertEqual(preset["preset_name"], "test_preset")
        self.assertIn("fingerprint", preset)
        self.assertIn("created_at", preset)

    def test_headers(self):
        """Test header generation."""
        fp = self.gen.generate()
        self.assertIn("headers", fp)
        self.assertIn("accept_language", fp["headers"])
        self.assertIn("sec_ch_ua", fp["headers"])

    def test_reproducible_with_seed(self):
        """Test that same seed produces same fingerprint."""
        gen1 = FingerprintGenerator(seed=123)
        gen2 = FingerprintGenerator(seed=123)
        fp1 = gen1.generate()
        fp2 = gen2.generate()
        self.assertEqual(fp1["user_agent"], fp2["user_agent"])
        self.assertEqual(fp1["timezone"], fp2["timezone"])


class TestHealthChecker(unittest.TestCase):
    """Tests for HealthChecker class."""

    def setUp(self):
        """Set up temporary environment for testing."""
        self.temp_dir = tempfile.mkdtemp()
        self.config = GlobalConfig()
        self.config.data = {
            "version": "1.0.0",
            "storage_dir": os.path.join(self.temp_dir, "profiles"),
            "default_browser": "chrome",
            "expiration_days": 90,
        }
        self.display = Display(no_color=True)
        self.checker = HealthChecker(config=self.config, display=self.display)
        self.manager = ProfileManager(config=self.config, display=self.display)
        os.makedirs(self.config.get_storage_dir(), exist_ok=True)

    def tearDown(self):
        """Clean up temporary files."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_check_profile_size(self):
        """Test checking profile size."""
        self.manager.create_profile("size_test", browser="chrome")
        result = self.checker.check_profile_size("size_test")
        self.assertIn("total_size", result)
        self.assertGreater(result["total_size"], 0)

    def test_check_nonexistent_profile_size(self):
        """Test checking size of nonexistent profile."""
        result = self.checker.check_profile_size("nonexistent")
        self.assertIn("error", result)

    def test_check_sqlite_integrity(self):
        """Test SQLite integrity check."""
        # Create a valid SQLite database
        import sqlite3
        db_path = os.path.join(self.temp_dir, "test.db")
        conn = sqlite3.connect(db_path)
        conn.execute("CREATE TABLE test (id INTEGER PRIMARY KEY)")
        conn.commit()
        conn.close()

        result = self.checker.check_sqlite_integrity(db_path)
        self.assertTrue(result["exists"])
        self.assertTrue(result["integrity_ok"])

    def test_check_sqlite_missing(self):
        """Test SQLite integrity check on missing file."""
        result = self.checker.check_sqlite_integrity("/nonexistent/path.db")
        self.assertFalse(result["exists"])

    def test_check_profile_expiration(self):
        """Test profile expiration check."""
        self.manager.create_profile("exp_test", browser="chrome")
        result = self.checker.check_profile_expiration("exp_test", expiration_days=90)
        self.assertIn("expired", result)
        # Newly created profile should not be expired
        self.assertFalse(result["expired"])

    def test_check_profile_expiration_custom_days(self):
        """Test profile expiration with custom days."""
        self.manager.create_profile("exp_custom", browser="chrome")
        result = self.checker.check_profile_expiration("exp_custom", expiration_days=0)
        # With 0 days, should be expired immediately
        self.assertTrue(result["expired"])

    def test_get_cache_size(self):
        """Test cache size calculation."""
        self.manager.create_profile("cache_test", browser="chrome")
        result = self.checker.get_cache_size("cache_test")
        self.assertIn("total_cache_size", result)

    def test_run_full_check(self):
        """Test running a full health check."""
        self.manager.create_profile("health1", browser="chrome")
        self.manager.create_profile("health2", browser="firefox")
        result = self.checker.run_full_check()
        self.assertEqual(result["total_profiles"], 2)
        self.assertEqual(result["healthy"], 2)
        self.assertEqual(result["issues"], 0)

    def test_run_full_check_single(self):
        """Test running health check on a single profile."""
        self.manager.create_profile("single_check", browser="chrome")
        result = self.checker.run_full_check(profile_name="single_check")
        self.assertEqual(result["total_profiles"], 1)

    def test_fix_profile(self):
        """Test fixing a profile."""
        self.manager.create_profile("fix_test", browser="chrome")
        result = self.checker.fix_profile("fix_test")
        self.assertIn("fixes_applied", result)
        self.assertIn("fixes_count", result)


class TestStatsAnalyzer(unittest.TestCase):
    """Tests for StatsAnalyzer class."""

    def setUp(self):
        """Set up temporary environment for testing."""
        self.temp_dir = tempfile.mkdtemp()
        self.config = GlobalConfig()
        self.config.data = {
            "version": "1.0.0",
            "storage_dir": os.path.join(self.temp_dir, "profiles"),
            "default_browser": "chrome",
            "expiration_days": 90,
        }
        self.display = Display(no_color=True)
        self.analyzer = StatsAnalyzer(config=self.config, display=self.display)
        self.manager = ProfileManager(config=self.config, display=self.display)
        os.makedirs(self.config.get_storage_dir(), exist_ok=True)

    def tearDown(self):
        """Clean up temporary files."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_total_count_empty(self):
        """Test total count with no profiles."""
        self.assertEqual(self.analyzer.get_total_count(), 0)

    def test_total_count(self):
        """Test total count with profiles."""
        self.manager.create_profile("s1", browser="chrome")
        self.manager.create_profile("s2", browser="firefox")
        self.assertEqual(self.analyzer.get_total_count(), 2)

    def test_browser_distribution(self):
        """Test browser distribution calculation."""
        self.manager.create_profile("bd1", browser="chrome")
        self.manager.create_profile("bd2", browser="chrome")
        self.manager.create_profile("bd3", browser="firefox")
        dist = self.analyzer.get_browser_distribution()
        self.assertEqual(dist.get("chrome", 0), 2)
        self.assertEqual(dist.get("firefox", 0), 1)

    def test_total_disk_usage(self):
        """Test total disk usage calculation."""
        self.manager.create_profile("du1", browser="chrome")
        usage = self.analyzer.get_total_disk_usage()
        self.assertGreater(usage, 0)

    def test_recent_profiles(self):
        """Test recent profiles retrieval."""
        self.manager.create_profile("recent1", browser="chrome")
        recent = self.analyzer.get_recent_profiles(limit=5)
        self.assertEqual(len(recent), 1)

    def test_usage_ranking(self):
        """Test usage ranking."""
        self.manager.create_profile("rank1", browser="chrome")
        ranking = self.analyzer.get_usage_ranking(limit=5)
        self.assertEqual(len(ranking), 1)

    def test_largest_profiles(self):
        """Test largest profiles retrieval."""
        self.manager.create_profile("large1", browser="chrome")
        largest = self.analyzer.get_largest_profiles(limit=5)
        self.assertEqual(len(largest), 1)

    def test_full_stats(self):
        """Test full statistics report."""
        self.manager.create_profile("fs1", browser="chrome")
        self.manager.create_profile("fs2", browser="firefox")
        stats = self.analyzer.get_full_stats()
        self.assertEqual(stats["total_profiles"], 2)
        self.assertIn("browser_distribution", stats)
        self.assertGreater(stats["total_disk_usage"], 0)
        self.assertIn("recent_profiles", stats)
        self.assertIn("usage_ranking", stats)
        self.assertIn("largest_profiles", stats)


class TestExporter(unittest.TestCase):
    """Tests for Exporter class."""

    def setUp(self):
        """Set up exporter for testing."""
        self.display = Display(no_color=True)
        self.exporter = Exporter(display=self.display)
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up temporary files."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_export_profiles_json(self):
        """Test JSON export of profiles."""
        profiles = [
            {"name": "p1", "browser": "chrome", "size": 1024, "created_at": 1700000000},
            {"name": "p2", "browser": "firefox", "size": 2048, "created_at": 1700000000},
        ]
        result = self.exporter.export_profiles_json(profiles)
        data = json.loads(result)
        self.assertEqual(data["total_profiles"], 2)
        self.assertEqual(len(data["profiles"]), 2)

    def test_export_profiles_json_to_file(self):
        """Test JSON export to file."""
        profiles = [{"name": "p1", "browser": "chrome", "size": 1024}]
        output_path = os.path.join(self.temp_dir, "export.json")
        self.exporter.export_profiles_json(profiles, output_path=output_path)
        self.assertTrue(os.path.exists(output_path))

        with open(output_path, "r") as f:
            data = json.load(f)
        self.assertEqual(data["total_profiles"], 1)

    def test_export_profiles_csv(self):
        """Test CSV export of profiles."""
        profiles = [
            {"name": "p1", "browser": "chrome", "size": 1024, "created_at": 1700000000},
        ]
        result = self.exporter.export_profiles_csv(profiles)
        self.assertIn("Name", result)
        self.assertIn("p1", result)

    def test_export_profiles_csv_to_file(self):
        """Test CSV export to file."""
        profiles = [{"name": "p1", "browser": "chrome", "size": 1024}]
        output_path = os.path.join(self.temp_dir, "export.csv")
        self.exporter.export_profiles_csv(profiles, output_path=output_path)
        self.assertTrue(os.path.exists(output_path))

    def test_export_fingerprint_json(self):
        """Test fingerprint JSON export."""
        fp = {"user_agent": "test", "platform": "Win32"}
        result = self.exporter.export_fingerprint_json(fp, "test_profile")
        data = json.loads(result)
        self.assertEqual(data["profile_name"], "test_profile")
        self.assertEqual(data["fingerprint"]["user_agent"], "test")

    def test_export_stats_json(self):
        """Test statistics JSON export."""
        stats = {
            "total_profiles": 5,
            "total_disk_usage": 1048576,
            "average_profile_size": 209715,
            "total_launches": 10,
            "browser_distribution": {"chrome": 3, "firefox": 2},
            "per_browser_disk_usage": {"chrome": 629145, "firefox": 419430},
            "recent_profiles": [],
            "usage_ranking": [],
            "largest_profiles": [],
        }
        result = self.exporter.export_stats_json(stats)
        data = json.loads(result)
        self.assertEqual(data["statistics"]["total_profiles"], 5)

    def test_export_health_json(self):
        """Test health report JSON export."""
        report = {
            "summary": "All healthy",
            "total_profiles": 2,
            "healthy": 2,
            "issues": 0,
            "total_size": 2048,
            "total_cache": 512,
            "details": [],
        }
        result = self.exporter.export_health_json(report)
        data = json.loads(result)
        self.assertEqual(data["healthy"], 2)

    def test_export_invalid_format(self):
        """Test that invalid format raises error."""
        with self.assertRaises(ValueError):
            self.exporter.export([], format_type="xml", data_type="profiles")

    def test_export_invalid_data_type(self):
        """Test that invalid data type raises error."""
        with self.assertRaises(ValueError):
            self.exporter.export([], format_type="json", data_type="invalid")


if __name__ == "__main__":
    unittest.main()
