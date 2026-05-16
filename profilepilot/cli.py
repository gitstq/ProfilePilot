"""
Command-line interface for ProfilePilot.

Parses command-line arguments using argparse and dispatches to the
appropriate core modules for profile management, fingerprinting,
health checking, statistics, and export operations.
"""

import argparse
import json
import os
import sys
from typing import List, Optional

from profilepilot import __version__
from profilepilot.utils.config import GlobalConfig
from profilepilot.utils.display import Display


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser for ProfilePilot CLI.

    Returns:
        Configured ArgumentParser instance with all subcommands.
    """
    parser = argparse.ArgumentParser(
        prog="profilepilot",
        description="ProfilePilot - Lightweight Browser Profile Management & Isolation Engine",
        epilog="Use 'profilepilot <command> --help' for more information on a specific command.",
    )
    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"ProfilePilot v{__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # init command
    sub_init = subparsers.add_parser("init", help="Initialize ProfilePilot configuration")
    sub_init.add_argument(
        "--storage-dir",
        type=str,
        default=None,
        help="Custom storage directory for profiles",
    )
    sub_init.add_argument(
        "--default-browser",
        type=str,
        choices=["chrome", "edge", "firefox", "brave"],
        default="chrome",
        help="Default browser type (default: chrome)",
    )

    # create command
    sub_create = subparsers.add_parser("create", help="Create a new browser profile")
    sub_create.add_argument("name", type=str, help="Profile name")
    sub_create.add_argument(
        "-b", "--browser",
        type=str,
        choices=["chrome", "edge", "firefox", "brave"],
        default=None,
        help="Browser type (default: from config)",
    )
    sub_create.add_argument(
        "-f", "--fingerprint",
        action="store_true",
        default=False,
        help="Generate a fingerprint for this profile",
    )

    # delete command
    sub_delete = subparsers.add_parser("delete", help="Delete a browser profile")
    sub_delete.add_argument("name", type=str, help="Profile name")
    sub_delete.add_argument(
        "--force",
        action="store_true",
        default=False,
        help="Skip confirmation prompt",
    )

    # clone command
    sub_clone = subparsers.add_parser("clone", help="Clone a browser profile")
    sub_clone.add_argument("source", type=str, help="Source profile name")
    sub_clone.add_argument("destination", type=str, help="Destination profile name")

    # list command
    sub_list = subparsers.add_parser("list", help="List all browser profiles")
    sub_list.add_argument(
        "-b", "--browser",
        type=str,
        choices=["chrome", "edge", "firefox", "brave"],
        default=None,
        help="Filter by browser type",
    )
    sub_list.add_argument(
        "--sort",
        type=str,
        choices=["name", "created_at", "size", "browser", "last_used"],
        default="name",
        help="Sort profiles by field (default: name)",
    )
    sub_list.add_argument(
        "--desc",
        action="store_true",
        default=False,
        help="Sort in descending order",
    )
    sub_list.add_argument(
        "--format",
        type=str,
        choices=["table", "json", "csv"],
        default="table",
        help="Output format (default: table)",
    )
    sub_list.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Output file path (for json/csv format)",
    )

    # launch command
    sub_launch = subparsers.add_parser("launch", help="Launch a browser profile")
    sub_launch.add_argument("name", type=str, help="Profile name")
    sub_launch.add_argument(
        "-u", "--url",
        type=str,
        default=None,
        help="URL to open in the profile",
    )

    # fingerprint command
    sub_fp = subparsers.add_parser("fingerprint", help="Generate/update fingerprint for a profile")
    sub_fp.add_argument("name", type=str, help="Profile name")
    sub_fp.add_argument(
        "--browser-type",
        type=str,
        choices=["chrome", "firefox", "safari", "edge"],
        default=None,
        help="Browser type for fingerprint generation",
    )

    # health command
    sub_health = subparsers.add_parser("health", help="Run health check on profiles")
    sub_health.add_argument(
        "--name",
        type=str,
        default=None,
        help="Check a specific profile (default: all)",
    )
    sub_health.add_argument(
        "--fix",
        action="store_true",
        default=False,
        help="Attempt to fix detected issues",
    )
    sub_health.add_argument(
        "--days",
        type=int,
        default=None,
        help="Expiration threshold in days",
    )
    sub_health.add_argument(
        "--format",
        type=str,
        choices=["table", "json"],
        default="table",
        help="Output format (default: table)",
    )
    sub_health.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Output file path (for json format)",
    )

    # stats command
    sub_stats = subparsers.add_parser("stats", help="Show profile statistics")
    sub_stats.add_argument(
        "--format",
        type=str,
        choices=["table", "json"],
        default="table",
        help="Output format (default: table)",
    )
    sub_stats.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Output file path (for json format)",
    )

    # export command
    sub_export = subparsers.add_parser("export", help="Export profile data")
    sub_export.add_argument(
        "--format",
        type=str,
        choices=["json", "csv"],
        default="json",
        help="Export format (default: json)",
    )
    sub_export.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Output file path",
    )
    sub_export.add_argument(
        "--type",
        type=str,
        choices=["profiles", "stats", "health"],
        default="profiles",
        help="Data type to export (default: profiles)",
    )

    # dashboard command
    sub_dash = subparsers.add_parser("dashboard", help="Open TUI interactive dashboard")

    # batch command
    sub_batch = subparsers.add_parser("batch", help="Batch operations")
    batch_subparsers = sub_batch.add_subparsers(dest="batch_command", help="Batch subcommands")

    # batch create
    sub_batch_create = batch_subparsers.add_parser("create", help="Batch create profiles")
    sub_batch_create.add_argument("count", type=int, help="Number of profiles to create")
    sub_batch_create.add_argument(
        "-b", "--browser",
        type=str,
        choices=["chrome", "edge", "firefox", "brave"],
        default=None,
        help="Browser type",
    )
    sub_batch_create.add_argument(
        "-p", "--prefix",
        type=str,
        default="profile",
        help="Name prefix (default: profile)",
    )
    sub_batch_create.add_argument(
        "-f", "--fingerprint",
        action="store_true",
        default=False,
        help="Generate fingerprints for profiles",
    )

    # batch delete
    sub_batch_delete = batch_subparsers.add_parser("delete", help="Batch delete profiles")
    sub_batch_delete.add_argument(
        "names",
        type=str,
        nargs="+",
        help="Profile names to delete",
    )
    sub_batch_delete.add_argument(
        "--force",
        action="store_true",
        default=False,
        help="Skip confirmation prompts",
    )

    # batch launch
    sub_batch_launch = batch_subparsers.add_parser("launch", help="Batch launch profiles")
    sub_batch_launch.add_argument(
        "names",
        type=str,
        nargs="+",
        help="Profile names to launch",
    )
    sub_batch_launch.add_argument(
        "-u", "--url",
        type=str,
        default=None,
        help="URL to open in each profile",
    )

    # cleanup command
    sub_cleanup = subparsers.add_parser("cleanup", help="Clean up expired profiles")
    sub_cleanup.add_argument(
        "--days",
        type=int,
        default=None,
        help="Expiration threshold in days (default: from config)",
    )
    sub_cleanup.add_argument(
        "--dry-run",
        action="store_true",
        default=False,
        help="Show what would be deleted without actually deleting",
    )

    return parser


def cmd_init(args: argparse.Namespace, config: GlobalConfig, display: Display) -> int:
    """Handle the 'init' command.

    Args:
        args: Parsed command-line arguments.
        config: GlobalConfig instance.
        display: Display instance.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    display.print_banner()
    display.print_info("Initializing ProfilePilot...")

    config.load()

    if args.storage_dir:
        config.set("storage_dir", os.path.abspath(args.storage_dir))

    config.set("default_browser", args.default_browser)

    # Create storage directory
    storage_dir = config.get_storage_dir()
    os.makedirs(storage_dir, exist_ok=True)

    config.save()

    display.print_success(f"Configuration saved to: {config.config_path}")
    display.print_success(f"Profile storage directory: {storage_dir}")
    display.print_success(f"Default browser: {args.default_browser}")

    # Detect installed browsers
    from profilepilot.core.manager import ProfileManager
    manager = ProfileManager(config=config, display=display)
    detected = manager.detect_browsers()

    if detected:
        display.print_info("Detected browsers:")
        for browser_type, exe_path in detected.items():
            display.print_key_value(f"  {browser_type}", exe_path)
    else:
        display.print_warning("No browsers detected. You can still create profiles manually.")

    return 0


def cmd_create(args: argparse.Namespace, config: GlobalConfig, display: Display) -> int:
    """Handle the 'create' command.

    Args:
        args: Parsed command-line arguments.
        config: GlobalConfig instance.
        display: Display instance.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    config.load()
    browser = args.browser or config.get_default_browser()

    from profilepilot.core.manager import ProfileManager
    manager = ProfileManager(config=config, display=display)

    try:
        result = manager.create_profile(
            name=args.name,
            browser=browser,
            fingerprint=args.fingerprint,
        )
        display.print_success(f"Created profile '{result['name']}'")
        display.print_key_value("Browser", result["browser"])
        display.print_key_value("Path", result["path"])
        if result["fingerprint"]:
            display.print_key_value("Fingerprint", "Generated")
        return 0
    except (ValueError, RuntimeError) as e:
        display.print_error(str(e))
        return 1


def cmd_delete(args: argparse.Namespace, config: GlobalConfig, display: Display) -> int:
    """Handle the 'delete' command.

    Args:
        args: Parsed command-line arguments.
        config: GlobalConfig instance.
        display: Display instance.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    config.load()

    from profilepilot.core.manager import ProfileManager
    manager = ProfileManager(config=config, display=display)

    try:
        if manager.delete_profile(args.name, force=args.force):
            display.print_success(f"Deleted profile '{args.name}'")
            return 0
        return 1
    except (ValueError, RuntimeError) as e:
        display.print_error(str(e))
        return 1


def cmd_clone(args: argparse.Namespace, config: GlobalConfig, display: Display) -> int:
    """Handle the 'clone' command.

    Args:
        args: Parsed command-line arguments.
        config: GlobalConfig instance.
        display: Display instance.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    config.load()

    from profilepilot.core.manager import ProfileManager
    manager = ProfileManager(config=config, display=display)

    try:
        result = manager.clone_profile(args.source, args.destination)
        display.print_success(f"Cloned '{args.source}' to '{result['name']}'")
        display.print_key_value("Browser", result["browser"])
        display.print_key_value("Path", result["path"])
        return 0
    except (ValueError, RuntimeError) as e:
        display.print_error(str(e))
        return 1


def cmd_list(args: argparse.Namespace, config: GlobalConfig, display: Display) -> int:
    """Handle the 'list' command.

    Args:
        args: Parsed command-line arguments.
        config: GlobalConfig instance.
        display: Display instance.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    config.load()

    from profilepilot.core.manager import ProfileManager
    from profilepilot.utils.export import Exporter
    manager = ProfileManager(config=config, display=display)
    exporter = Exporter(display=display)

    profiles = manager.list_profiles(
        browser=args.browser,
        sort_by=args.sort,
        sort_desc=args.desc,
    )

    if args.format == "table":
        if not profiles:
            display.print_info("No profiles found.")
            return 0

        headers = ["Name", "Browser", "Size", "Created", "Last Used", "Launches", "FP"]
        rows = []
        for p in profiles:
            fp_icon = "Y" if p.get("fingerprint") else "N"
            rows.append([
                p.get("name", ""),
                p.get("browser", ""),
                display.format_size(p.get("size", 0)),
                display.format_timestamp(p.get("created_at", 0)),
                display.format_timestamp(p.get("last_used", 0)) if p.get("last_used") else "Never",
                str(p.get("launch_count", 0)),
                fp_icon,
            ])
        print(display.table(headers, rows))
        print(f"\n  Total: {len(profiles)} profile(s)")
    elif args.format in ("json", "csv"):
        exporter.export(
            profiles,
            format_type=args.format,
            output_path=args.output,
            data_type="profiles",
        )

    return 0


def cmd_launch(args: argparse.Namespace, config: GlobalConfig, display: Display) -> int:
    """Handle the 'launch' command.

    Args:
        args: Parsed command-line arguments.
        config: GlobalConfig instance.
        display: Display instance.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    config.load()

    from profilepilot.core.manager import ProfileManager
    manager = ProfileManager(config=config, display=display)

    try:
        manager.launch_profile(args.name, url=args.url)
        display.print_success(f"Launched profile '{args.name}'")
        if args.url:
            display.print_info(f"URL: {args.url}")
        return 0
    except (ValueError, RuntimeError) as e:
        display.print_error(str(e))
        return 1


def cmd_fingerprint(args: argparse.Namespace, config: GlobalConfig, display: Display) -> int:
    """Handle the 'fingerprint' command.

    Args:
        args: Parsed command-line arguments.
        config: GlobalConfig instance.
        display: Display instance.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    config.load()

    from profilepilot.core.manager import ProfileManager
    from profilepilot.core.fingerprint import FingerprintGenerator
    manager = ProfileManager(config=config, display=display)
    generator = FingerprintGenerator()

    profile = manager.get_profile(args.name)
    if not profile:
        display.print_error(f"Profile '{args.name}' does not exist.")
        return 1

    try:
        fp = generator.generate_for_profile(args.name, profile["path"])
        display.print_success(f"Generated fingerprint for '{args.name}'")
        display.print_key_value("User-Agent", fp["user_agent"])
        display.print_key_value("Platform", fp["platform"])
        display.print_key_value("Screen", f"{fp['screen']['width']}x{fp['screen']['height']}")
        display.print_key_value("Timezone", fp["timezone"])
        display.print_key_value("Language", fp["language"])
        display.print_key_value("WebGL Renderer", fp["webgl"]["renderer"])
        display.print_key_value("Hardware Cores", str(fp["hardware"]["concurrency"]))
        display.print_key_value("Device Memory", f"{fp['hardware']['device_memory']} GB")
        display.print_key_value("Fonts Count", str(len(fp["fonts"])))

        # Update metadata
        import json
        meta_path = os.path.join(profile["path"], "profilepilot_meta.json")
        if os.path.exists(meta_path):
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    meta = json.load(f)
                meta["fingerprint_enabled"] = True
                meta["fingerprint_data"] = fp
                with open(meta_path, "w", encoding="utf-8") as f:
                    json.dump(meta, f, indent=2, ensure_ascii=False)
            except (json.JSONDecodeError, IOError):
                pass

        return 0
    except RuntimeError as e:
        display.print_error(str(e))
        return 1


def cmd_health(args: argparse.Namespace, config: GlobalConfig, display: Display) -> int:
    """Handle the 'health' command.

    Args:
        args: Parsed command-line arguments.
        config: GlobalConfig instance.
        display: Display instance.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    config.load()

    from profilepilot.core.health import HealthChecker
    from profilepilot.utils.export import Exporter
    checker = HealthChecker(config=config, display=display)
    exporter = Exporter(display=display)

    report = checker.run_full_check(
        profile_name=args.name,
        expiration_days=args.days,
    )

    if args.fix and args.name:
        fix_result = checker.fix_profile(args.name)
        if fix_result.get("fixes_applied"):
            display.print_success(f"Applied {fix_result['fixes_count']} fix(es):")
            for fix in fix_result["fixes_applied"]:
                display.print_info(f"  - {fix}")
        else:
            display.print_info("No fixes needed.")

    if args.format == "table":
        print(display.header("Health Check Report"))
        print(display.separator())
        print(f"  {display.bold('Summary:')} {report['summary']}")
        print()

        if report["details"]:
            headers = ["Profile", "Status", "Size", "Issues"]
            rows = []
            for detail in report["details"]:
                status = display.status_ok("Healthy") if detail["healthy"] else display.status_fail("Issues")
                issues = "; ".join(detail.get("issues", ["None"]))
                rows.append([
                    detail["name"],
                    status,
                    display.format_size(detail.get("size", 0)),
                    issues,
                ])
            print(display.table(headers, rows))
        else:
            display.print_info("No profiles to check.")
    elif args.format == "json":
        exporter.export_health_json(report, args.output)

    return 0


def cmd_stats(args: argparse.Namespace, config: GlobalConfig, display: Display) -> int:
    """Handle the 'stats' command.

    Args:
        args: Parsed command-line arguments.
        config: GlobalConfig instance.
        display: Display instance.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    config.load()

    from profilepilot.core.stats import StatsAnalyzer
    from profilepilot.utils.export import Exporter
    analyzer = StatsAnalyzer(config=config, display=display)
    exporter = Exporter(display=display)

    stats = analyzer.get_full_stats()

    if args.format == "table":
        print(display.header("Profile Statistics"))
        print(display.separator())

        display.print_key_value("Total Profiles", str(stats["total_profiles"]))
        display.print_key_value("Total Disk Usage", display.format_size(stats["total_disk_usage"]))
        display.print_key_value("Average Profile Size", display.format_size(stats["average_profile_size"]))
        display.print_key_value("Total Launches", str(stats["total_launches"]))
        print()

        # Browser distribution
        print(f"  {display.bold('Browser Distribution:')}")
        for browser, count in sorted(stats["browser_distribution"].items()):
            bar_len = int(count / max(stats["browser_distribution"].values()) * 20) if stats["browser_distribution"] else 0
            bar = display.green("#" * bar_len) + display.dim(" " * (20 - bar_len))
            print(f"    {browser:<12} {bar} {count}")
        print()

        # Recent profiles
        if stats["recent_profiles"]:
            print(f"  {display.bold('Recent Profiles:')}")
            headers = ["Name", "Browser", "Last Used", "Launches"]
            rows = []
            for p in stats["recent_profiles"]:
                rows.append([
                    p["name"],
                    p["browser"],
                    display.format_timestamp(p["last_used"]) if p["last_used"] else "Never",
                    str(p["launch_count"]),
                ])
            print(display.table(headers, rows))
            print()

        # Usage ranking
        if stats["usage_ranking"]:
            print(f"  {display.bold('Usage Ranking:')}")
            headers = ["Name", "Browser", "Launches"]
            rows = []
            for p in stats["usage_ranking"]:
                rows.append([
                    p["name"],
                    p["browser"],
                    str(p["launch_count"]),
                ])
            print(display.table(headers, rows))
            print()

        # Largest profiles
        if stats["largest_profiles"]:
            print(f"  {display.bold('Largest Profiles:')}")
            headers = ["Name", "Browser", "Size"]
            rows = []
            for p in stats["largest_profiles"]:
                rows.append([
                    p["name"],
                    p["browser"],
                    display.format_size(p["size"]),
                ])
            print(display.table(headers, rows))
    elif args.format == "json":
        exporter.export_stats_json(stats, args.output)

    return 0


def cmd_export(args: argparse.Namespace, config: GlobalConfig, display: Display) -> int:
    """Handle the 'export' command.

    Args:
        args: Parsed command-line arguments.
        config: GlobalConfig instance.
        display: Display instance.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    config.load()

    from profilepilot.utils.export import Exporter
    exporter = Exporter(display=display)

    if args.type == "profiles":
        from profilepilot.core.manager import ProfileManager
        manager = ProfileManager(config=config, display=display)
        profiles = manager.list_profiles()
        exporter.export(profiles, format_type=args.format, output_path=args.output, data_type="profiles")
    elif args.type == "stats":
        from profilepilot.core.stats import StatsAnalyzer
        analyzer = StatsAnalyzer(config=config, display=display)
        stats = analyzer.get_full_stats()
        exporter.export(stats, format_type=args.format, output_path=args.output, data_type="stats")
    elif args.type == "health":
        from profilepilot.core.health import HealthChecker
        checker = HealthChecker(config=config, display=display)
        report = checker.run_full_check()
        exporter.export(report, format_type=args.format, output_path=args.output, data_type="health")

    return 0


def cmd_dashboard(args: argparse.Namespace, config: GlobalConfig, display: Display) -> int:
    """Handle the 'dashboard' command.

    Args:
        args: Parsed command-line arguments.
        config: GlobalConfig instance.
        display: Display instance.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    config.load()

    from profilepilot.tui.dashboard import Dashboard
    dashboard = Dashboard(config=config, display=display)
    dashboard.run()
    return 0


def cmd_batch(args: argparse.Namespace, config: GlobalConfig, display: Display) -> int:
    """Handle the 'batch' command.

    Args:
        args: Parsed command-line arguments.
        config: GlobalConfig instance.
        display: Display instance.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    config.load()

    from profilepilot.core.manager import ProfileManager
    manager = ProfileManager(config=config, display=display)

    if args.batch_command == "create":
        browser = args.browser or config.get_default_browser()
        results = manager.batch_create(
            count=args.count,
            browser=browser,
            prefix=args.prefix,
            fingerprint=args.fingerprint,
        )
        display.print_success(f"Created {len(results)}/{args.count} profile(s)")
        return 0

    elif args.batch_command == "delete":
        success, failed = manager.batch_delete(args.names, force=args.force)
        display.print_success(f"Deleted {success} profile(s), {failed} failed")
        return 0 if failed == 0 else 1

    elif args.batch_command == "launch":
        success, failed = manager.batch_launch(args.names, url=args.url)
        display.print_success(f"Launched {success} profile(s), {failed} failed")
        return 0 if failed == 0 else 1

    else:
        display.print_error(f"Unknown batch command: {args.batch_command}")
        display.print_info("Use 'profilepilot batch --help' for available subcommands")
        return 1


def cmd_cleanup(args: argparse.Namespace, config: GlobalConfig, display: Display) -> int:
    """Handle the 'cleanup' command.

    Args:
        args: Parsed command-line arguments.
        config: GlobalConfig instance.
        display: Display instance.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    config.load()

    from profilepilot.core.manager import ProfileManager
    from profilepilot.core.health import HealthChecker
    manager = ProfileManager(config=config, display=display)
    checker = HealthChecker(config=config, display=display)

    profiles = manager.list_profiles()
    if not profiles:
        display.print_info("No profiles to clean up.")
        return 0

    expiration_days = args.days if args.days is not None else config.get_expiration_days()
    expired = []

    for profile in profiles:
        exp = checker.check_profile_expiration(profile["name"], expiration_days)
        if exp.get("expired", False):
            expired.append(profile["name"])

    if not expired:
        display.print_success(f"No profiles older than {expiration_days} days found.")
        return 0

    display.print_info(f"Found {len(expired)} expired profile(s) (> {expiration_days} days):")
    for name in expired:
        display.print_key_value(f"  {name}", "")

    if args.dry_run:
        display.print_info("Dry run: no profiles were deleted.")
        return 0

    if not display.confirm(f"Delete {len(expired)} expired profile(s)?", default=False):
        display.print_info("Cleanup cancelled.")
        return 0

    success, failed = manager.batch_delete(expired, force=True)
    display.print_success(f"Cleaned up {success} profile(s), {failed} failed")
    return 0 if failed == 0 else 1


def main(argv: Optional[List[str]] = None) -> int:
    """Main entry point for the ProfilePilot CLI.

    Parses command-line arguments and dispatches to the appropriate handler.

    Args:
        argv: Optional list of command-line arguments. Uses sys.argv if None.

    Returns:
        Exit code (0 for success, non-zero for errors).
    """
    parser = create_parser()
    args = parser.parse_args(argv)

    display = Display()
    config = GlobalConfig()

    if not args.command:
        parser.print_help()
        return 0

    dispatch = {
        "init": cmd_init,
        "create": cmd_create,
        "delete": cmd_delete,
        "clone": cmd_clone,
        "list": cmd_list,
        "launch": cmd_launch,
        "fingerprint": cmd_fingerprint,
        "health": cmd_health,
        "stats": cmd_stats,
        "export": cmd_export,
        "dashboard": cmd_dashboard,
        "batch": cmd_batch,
        "cleanup": cmd_cleanup,
    }

    handler = dispatch.get(args.command)
    if handler:
        try:
            return handler(args, config, display)
        except KeyboardInterrupt:
            print()
            display.print_info("Operation cancelled.")
            return 130
        except Exception as e:
            display.print_error(f"Unexpected error: {e}")
            return 1
    else:
        parser.print_help()
        return 1
