"""
Export utilities for ProfilePilot.

Provides functionality to export profile data and fingerprints
in JSON and CSV formats.
"""

import csv
import io
import json
import os
import time
from typing import Any, Dict, List, Optional

from profilepilot.utils.display import Display


class Exporter:
    """Exports profile data and fingerprints to various formats.

    Supports JSON and CSV export of profile lists, profile details,
    and fingerprint presets.

    Attributes:
        display: Display instance for terminal output.
    """

    def __init__(self, display: Optional[Display] = None):
        """Initialize Exporter.

        Args:
            display: Optional Display instance.
        """
        self.display = display or Display()

    def export_profiles_json(
        self,
        profiles: List[Dict[str, Any]],
        output_path: Optional[str] = None,
        pretty: bool = True,
    ) -> str:
        """Export profile list to JSON format.

        Args:
            profiles: List of profile information dictionaries.
            output_path: Optional file path to write JSON to.
                        If None, returns the JSON string.
            pretty: Use indented formatting if True.

        Returns:
            JSON string of the exported data.

        Raises:
            IOError: If writing to file fails.
        """
        export_data = {
            "exported_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "total_profiles": len(profiles),
            "profiles": [],
        }

        for profile in profiles:
            export_profile = {
                "name": profile.get("name", ""),
                "browser": profile.get("browser", "unknown"),
                "size_bytes": profile.get("size", 0),
                "size_human": self.display.format_size(profile.get("size", 0)),
                "created_at": self.display.format_timestamp(profile.get("created_at", 0)),
                "last_used": self.display.format_timestamp(profile.get("last_used", 0)),
                "launch_count": profile.get("launch_count", 0),
                "fingerprint": profile.get("fingerprint", False),
                "path": profile.get("path", ""),
            }
            export_data["profiles"].append(export_profile)

        indent = 2 if pretty else None
        json_str = json.dumps(export_data, indent=indent, ensure_ascii=False)

        if output_path:
            os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(json_str)
            self.display.print_success(f"Exported {len(profiles)} profile(s) to {output_path}")

        return json_str

    def export_profiles_csv(
        self,
        profiles: List[Dict[str, Any]],
        output_path: Optional[str] = None,
    ) -> str:
        """Export profile list to CSV format.

        Args:
            profiles: List of profile information dictionaries.
            output_path: Optional file path to write CSV to.
                        If None, returns the CSV string.

        Returns:
            CSV string of the exported data.

        Raises:
            IOError: If writing to file fails.
        """
        headers = [
            "Name", "Browser", "Size (Bytes)", "Size (Human)",
            "Created At", "Last Used", "Launch Count", "Fingerprint", "Path",
        ]

        rows = []
        for profile in profiles:
            rows.append([
                profile.get("name", ""),
                profile.get("browser", "unknown"),
                str(profile.get("size", 0)),
                self.display.format_size(profile.get("size", 0)),
                self.display.format_timestamp(profile.get("created_at", 0)),
                self.display.format_timestamp(profile.get("last_used", 0)),
                str(profile.get("launch_count", 0)),
                str(profile.get("fingerprint", False)),
                profile.get("path", ""),
            ])

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(headers)
        writer.writerows(rows)
        csv_str = output.getvalue()

        if output_path:
            os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
            with open(output_path, "w", encoding="utf-8", newline="") as f:
                f.write(csv_str)
            self.display.print_success(f"Exported {len(profiles)} profile(s) to {output_path}")

        return csv_str

    def export_fingerprint_json(
        self,
        fingerprint: Dict[str, Any],
        profile_name: str,
        output_path: Optional[str] = None,
    ) -> str:
        """Export a fingerprint preset to JSON format.

        Args:
            fingerprint: Fingerprint data dictionary.
            profile_name: Name of the associated profile.
            output_path: Optional file path to write JSON to.

        Returns:
            JSON string of the exported fingerprint.

        Raises:
            IOError: If writing to file fails.
        """
        export_data = {
            "exported_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "profile_name": profile_name,
            "fingerprint": fingerprint,
        }

        json_str = json.dumps(export_data, indent=2, ensure_ascii=False)

        if output_path:
            os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(json_str)
            self.display.print_success(f"Exported fingerprint for '{profile_name}' to {output_path}")

        return json_str

    def export_stats_json(
        self,
        stats: Dict[str, Any],
        output_path: Optional[str] = None,
    ) -> str:
        """Export statistics report to JSON format.

        Args:
            stats: Statistics data dictionary.
            output_path: Optional file path to write JSON to.

        Returns:
            JSON string of the exported statistics.

        Raises:
            IOError: If writing to file fails.
        """
        export_data = {
            "exported_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "statistics": {
                "total_profiles": stats.get("total_profiles", 0),
                "total_disk_usage": stats.get("total_disk_usage", 0),
                "total_disk_usage_human": self.display.format_size(stats.get("total_disk_usage", 0)),
                "average_profile_size": stats.get("average_profile_size", 0),
                "average_profile_size_human": self.display.format_size(stats.get("average_profile_size", 0)),
                "total_launches": stats.get("total_launches", 0),
                "browser_distribution": stats.get("browser_distribution", {}),
                "per_browser_disk_usage": {
                    k: self.display.format_size(v)
                    for k, v in stats.get("per_browser_disk_usage", {}).items()
                },
            },
            "recent_profiles": [
                {
                    "name": p.get("name", ""),
                    "browser": p.get("browser", ""),
                    "last_used": self.display.format_timestamp(p.get("last_used", 0)),
                    "launch_count": p.get("launch_count", 0),
                }
                for p in stats.get("recent_profiles", [])
            ],
            "usage_ranking": [
                {
                    "name": p.get("name", ""),
                    "browser": p.get("browser", ""),
                    "launch_count": p.get("launch_count", 0),
                }
                for p in stats.get("usage_ranking", [])
            ],
            "largest_profiles": [
                {
                    "name": p.get("name", ""),
                    "browser": p.get("browser", ""),
                    "size": self.display.format_size(p.get("size", 0)),
                }
                for p in stats.get("largest_profiles", [])
            ],
        }

        json_str = json.dumps(export_data, indent=2, ensure_ascii=False)

        if output_path:
            os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(json_str)
            self.display.print_success(f"Exported statistics to {output_path}")

        return json_str

    def export_health_json(
        self,
        health_report: Dict[str, Any],
        output_path: Optional[str] = None,
    ) -> str:
        """Export health check report to JSON format.

        Args:
            health_report: Health check report dictionary.
            output_path: Optional file path to write JSON to.

        Returns:
            JSON string of the exported health report.

        Raises:
            IOError: If writing to file fails.
        """
        export_data = {
            "exported_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "summary": health_report.get("summary", ""),
            "total_profiles": health_report.get("total_profiles", 0),
            "healthy": health_report.get("healthy", 0),
            "issues": health_report.get("issues", 0),
            "total_size": health_report.get("total_size", 0),
            "total_size_human": self.display.format_size(health_report.get("total_size", 0)),
            "total_cache": health_report.get("total_cache", 0),
            "total_cache_human": self.display.format_size(health_report.get("total_cache", 0)),
            "details": health_report.get("details", []),
        }

        json_str = json.dumps(export_data, indent=2, ensure_ascii=False)

        if output_path:
            os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(json_str)
            self.display.print_success(f"Exported health report to {output_path}")

        return json_str

    def export(
        self,
        data: Any,
        format_type: str = "json",
        output_path: Optional[str] = None,
        data_type: str = "profiles",
    ) -> str:
        """Generic export method that dispatches to specific exporters.

        Args:
            data: Data to export (profiles list, fingerprint dict, stats dict, etc.).
            format_type: Export format ('json' or 'csv').
            output_path: Optional file path to write to.
            data_type: Type of data being exported ('profiles', 'fingerprint', 'stats', 'health').

        Returns:
            Exported data as string.

        Raises:
            ValueError: If format_type or data_type is not supported.
        """
        if format_type not in ("json", "csv"):
            raise ValueError(f"Unsupported format '{format_type}'. Use 'json' or 'csv'.")

        if data_type == "profiles":
            if format_type == "json":
                return self.export_profiles_json(data, output_path)
            else:
                return self.export_profiles_csv(data, output_path)
        elif data_type == "fingerprint":
            if format_type == "csv":
                raise ValueError("CSV format is not supported for fingerprint export.")
            return self.export_fingerprint_json(data.get("fingerprint", data), data.get("name", "unknown"), output_path)
        elif data_type == "stats":
            if format_type == "csv":
                raise ValueError("CSV format is not supported for stats export.")
            return self.export_stats_json(data, output_path)
        elif data_type == "health":
            if format_type == "csv":
                raise ValueError("CSV format is not supported for health report export.")
            return self.export_health_json(data, output_path)
        else:
            raise ValueError(f"Unsupported data type '{data_type}'.")
