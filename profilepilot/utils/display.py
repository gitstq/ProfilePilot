"""
Terminal display utilities for ProfilePilot.

Provides colored output, table rendering, progress bars, and status icons
using ANSI escape codes. Zero external dependencies.
"""

import os
import sys
import time
from typing import Any, Dict, List, Optional, Tuple


class Display:
    """Terminal display utility class.

    Provides colored output, table rendering, progress bars, and status icons
    using ANSI escape codes. Automatically disables colors when output is
    redirected to a file or when NO_COLOR environment variable is set.
    """

    # ANSI color codes
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    UNDERLINE = "\033[4m"
    BLINK = "\033[5m"
    REVERSE = "\033[7m"

    # Foreground colors
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    GRAY = "\033[90m"

    # Background colors
    BG_BLACK = "\033[40m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    BG_MAGENTA = "\033[45m"
    BG_CYAN = "\033[46m"
    BG_WHITE = "\033[47m"

    def __init__(self, no_color: bool = False):
        """Initialize Display with optional color override.

        Args:
            no_color: If True, disable all colored output.
        """
        self.no_color = no_color or bool(os.environ.get("NO_COLOR", ""))
        self._is_tty = sys.stdout.isatty() if not self.no_color else False

    def _colorize(self, text: str, color: str) -> str:
        """Apply color to text if colors are enabled.

        Args:
            text: The text to colorize.
            color: ANSI color code string.

        Returns:
            Colorized text if colors are enabled, otherwise plain text.
        """
        if self.no_color or not self._is_tty:
            return text
        return f"{color}{text}{self.RESET}"

    def bold(self, text: str) -> str:
        """Return text in bold.

        Args:
            text: The text to make bold.

        Returns:
            Bold-formatted text.
        """
        return self._colorize(text, self.BOLD)

    def red(self, text: str) -> str:
        """Return text in red.

        Args:
            text: The text to color red.

        Returns:
            Red-colored text.
        """
        return self._colorize(text, self.RED)

    def green(self, text: str) -> str:
        """Return text in green.

        Args:
            text: The text to color green.

        Returns:
            Green-colored text.
        """
        return self._colorize(text, self.GREEN)

    def yellow(self, text: str) -> str:
        """Return text in yellow.

        Args:
            text: The text to color yellow.

        Returns:
            Yellow-colored text.
        """
        return self._colorize(text, self.YELLOW)

    def blue(self, text: str) -> str:
        """Return text in blue.

        Args:
            text: The text to color blue.

        Returns:
            Blue-colored text.
        """
        return self._colorize(text, self.BLUE)

    def magenta(self, text: str) -> str:
        """Return text in magenta.

        Args:
            text: The text to color magenta.

        Returns:
            Magenta-colored text.
        """
        return self._colorize(text, self.MAGENTA)

    def cyan(self, text: str) -> str:
        """Return text in cyan.

        Args:
            text: The text to color cyan.

        Returns:
            Cyan-colored text.
        """
        return self._colorize(text, self.CYAN)

    def dim(self, text: str) -> str:
        """Return text in dim style.

        Args:
            text: The text to dim.

        Returns:
            Dim-styled text.
        """
        return self._colorize(text, self.DIM)

    def status_ok(self, text: str = "OK") -> str:
        """Return a green OK status indicator.

        Args:
            text: The status text (default: "OK").

        Returns:
            Green-colored status text with checkmark.
        """
        return self.green(f"[{text}]")

    def status_fail(self, text: str = "FAIL") -> str:
        """Return a red FAIL status indicator.

        Args:
            text: The status text (default: "FAIL").

        Returns:
            Red-colored status text with cross mark.
        """
        return self.red(f"[{text}]")

    def status_warn(self, text: str = "WARN") -> str:
        """Return a yellow WARN status indicator.

        Args:
            text: The status text (default: "WARN").

        Returns:
            Yellow-colored status text with warning symbol.
        """
        return self.yellow(f"[{text}]")

    def status_info(self, text: str = "INFO") -> str:
        """Return a blue INFO status indicator.

        Args:
            text: The status text (default: "INFO").

        Returns:
            Blue-colored status text.
        """
        return self.blue(f"[{text}]")

    def icon_success(self) -> str:
        """Return a success icon.

        Returns:
            Green checkmark icon.
        """
        return self.green("+")

    def icon_error(self) -> str:
        """Return an error icon.

        Returns:
            Red cross icon.
        """
        return self.red("-")

    def icon_warning(self) -> str:
        """Return a warning icon.

        Returns:
            Yellow exclamation icon.
        """
        return self.yellow("!")

    def icon_info(self) -> str:
        """Return an info icon.

        Returns:
            Blue info icon.
        """
        return self.blue("*")

    def header(self, text: str, char: str = "=", width: int = 60) -> str:
        """Create a header line with centered text.

        Args:
            text: The header text.
            char: Character used for the border (default: "=").
            width: Total width of the header (default: 60).

        Returns:
            Formatted header string.
        """
        if len(text) >= width - 4:
            return self.bold(f" {char * width}")
        side = (width - len(text) - 2) // 2
        line = f" {char * side} {self.bold(text)} {char * (width - side - len(text) - 2)}"
        return line[:width + 10]

    def separator(self, char: str = "-", width: int = 60) -> str:
        """Create a separator line.

        Args:
            char: Character used for the separator (default: "-").
            width: Total width of the separator (default: 60).

        Returns:
            Formatted separator string.
        """
        return char * width

    def table(
        self,
        headers: List[str],
        rows: List[List[str]],
        padding: int = 2,
        max_col_width: int = 40,
    ) -> str:
        """Render a formatted table.

        Calculates column widths based on content, truncates long values,
        and aligns headers and rows into a clean table format.

        Args:
            headers: List of column header strings.
            rows: List of rows, where each row is a list of strings.
            padding: Number of spaces between columns (default: 2).
            max_col_width: Maximum width for any column (default: 40).

        Returns:
            Formatted table as a string.
        """
        if not headers or not rows:
            return ""

        # Calculate column widths
        col_count = len(headers)
        widths = [len(h) for h in headers]

        for row in rows:
            for i, cell in enumerate(row):
                if i < col_count:
                    cell_str = str(cell)
                    widths[i] = min(max(widths[i], len(cell_str)), max_col_width)

        # Build format string
        col_formats = []
        for w in widths:
            col_formats.append(f"{{:<{w}}}")
        format_str = (" " * padding).join(col_formats)

        # Truncate helper
        def truncate(val: str, width: int) -> str:
            s = str(val)
            if len(s) > width:
                return s[: width - 3] + "..."
            return s

        # Build header
        header_cells = [truncate(h, w) for h, w in zip(headers, widths)]
        lines = []
        lines.append(self.bold(format_str.format(*header_cells)))
        lines.append(self.separator("-", sum(widths) + padding * (col_count - 1)))

        # Build rows
        for row in rows:
            row_cells = []
            for i in range(col_count):
                if i < len(row):
                    row_cells.append(truncate(str(row[i]), widths[i]))
                else:
                    row_cells.append("")
            lines.append(format_str.format(*row_cells))

        return "\n".join(lines)

    def progress_bar(
        self,
        current: int,
        total: int,
        width: int = 40,
        prefix: str = "",
        suffix: str = "",
    ) -> str:
        """Render a progress bar string.

        Args:
            current: Current progress value.
            total: Total value for completion.
            width: Width of the progress bar in characters (default: 40).
            prefix: Text before the progress bar.
            suffix: Text after the progress bar.

        Returns:
            Formatted progress bar string.
        """
        if total <= 0:
            percent = 100.0
            filled = width
        else:
            percent = (current / total) * 100
            filled = int(width * current / total)

        bar = self.green("\u2588" * filled) + self.dim("\u2591" * (width - filled))
        result = f"{prefix} {bar} {percent:5.1f}% {suffix}"
        return result

    def progress_iter(self, items: List[Any], prefix: str = "") -> None:
        """Display a progress bar while iterating over items.

        Args:
            items: List of items to iterate over.
            prefix: Prefix text for the progress bar.
        """
        total = len(items)
        for i, item in enumerate(items):
            bar = self.progress_bar(i + 1, total, prefix=prefix)
            sys.stdout.write(f"\r{bar}")
            sys.stdout.flush()
            yield item
        sys.stdout.write("\n")
        sys.stdout.flush()

    def print_banner(self) -> None:
        """Print the ProfilePilot ASCII banner."""
        banner = r"""
  ____                      _       ____  ____
 |  _ \ _ __ _____  ___   _| | __ _|  _ \| __ )
 | |_) | '__/ _ \ \/ / | | | |/ _` | | | |  _ \
 |  __/| | | (_) >  <| |_| | | (_| | |_| | |_) |
 |_|   |_|  \___/_/\_\\__,_|_|\__,_|____/|____/

"""
        print(self.cyan(banner))

    def print_success(self, message: str) -> None:
        """Print a success message with icon.

        Args:
            message: The success message to print.
        """
        print(f"  {self.icon_success()} {message}")

    def print_error(self, message: str) -> None:
        """Print an error message with icon.

        Args:
            message: The error message to print.
        """
        print(f"  {self.icon_error()} {self.red(message)}", file=sys.stderr)

    def print_warning(self, message: str) -> None:
        """Print a warning message with icon.

        Args:
            message: The warning message to print.
        """
        print(f"  {self.icon_warning()} {self.yellow(message)}")

    def print_info(self, message: str) -> None:
        """Print an info message with icon.

        Args:
            message: The info message to print.
        """
        print(f"  {self.icon_info()} {self.blue(message)}")

    def print_key_value(self, key: str, value: str, indent: int = 2) -> None:
        """Print a key-value pair with formatting.

        Args:
            key: The key label.
            value: The value to display.
            indent: Number of spaces for indentation (default: 2).
        """
        prefix = " " * indent
        print(f"{prefix}{self.cyan(key + ':')} {value}")

    def format_size(self, size_bytes: int) -> str:
        """Format a byte size into a human-readable string.

        Args:
            size_bytes: Size in bytes.

        Returns:
            Human-readable size string (e.g., "1.5 MB").
        """
        if size_bytes < 0:
            return "0 B"
        units = ["B", "KB", "MB", "GB", "TB"]
        unit_index = 0
        size = float(size_bytes)
        while size >= 1024.0 and unit_index < len(units) - 1:
            size /= 1024.0
            unit_index += 1
        if unit_index == 0:
            return f"{int(size)} {units[unit_index]}"
        return f"{size:.1f} {units[unit_index]}"

    def format_timestamp(self, timestamp: float) -> str:
        """Format a Unix timestamp into a readable date string.

        Args:
            timestamp: Unix timestamp (seconds since epoch).

        Returns:
            Formatted date string (YYYY-MM-DD HH:MM:SS).
        """
        if timestamp is None or timestamp <= 0:
            return "N/A"
        try:
            from datetime import datetime
            dt = datetime.fromtimestamp(timestamp)
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except (OSError, ValueError):
            return "N/A"

    def browser_icon(self, browser: str) -> str:
        """Return a text icon for a browser type.

        Args:
            browser: Browser name (chrome, edge, firefox, brave).

        Returns:
            Text icon representing the browser.
        """
        icons = {
            "chrome": self.yellow("[C]"),
            "edge": self.blue("[E]"),
            "firefox": self.magenta("[F]"),
            "brave": self.red("[B]"),
        }
        return icons.get(browser.lower(), self.dim("[?]"))

    def confirm(self, message: str, default: bool = False) -> bool:
        """Ask user for a yes/no confirmation.

        Args:
            message: The confirmation question.
            default: Default value if user presses Enter.

        Returns:
            True if user confirms, False otherwise.
        """
        hint = "Y/n" if default else "y/N"
        try:
            response = input(f"  {message} ({hint}): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            return default
        if not response:
            return default
        return response in ("y", "yes")

    def prompt(self, message: str, default: str = "") -> str:
        """Prompt user for text input.

        Args:
            message: The prompt message.
            default: Default value if user presses Enter.

        Returns:
            User input string, or default if empty.
        """
        if default:
            try:
                response = input(f"  {message} [{default}]: ").strip()
            except (EOFError, KeyboardInterrupt):
                return default
            return response if response else default
        else:
            try:
                return input(f"  {message}: ").strip()
            except (EOFError, KeyboardInterrupt):
                return default
