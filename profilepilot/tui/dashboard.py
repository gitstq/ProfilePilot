"""
TUI Interactive Dashboard for ProfilePilot.

Provides a terminal-based interactive dashboard using the curses library
from Python's standard library. Displays profile overview, allows browsing,
searching, and performing actions via keyboard shortcuts.
"""

import curses
import os
import time
from typing import Any, Dict, List, Optional, Tuple

from profilepilot.utils.config import GlobalConfig
from profilepilot.utils.display import Display


class Dashboard:
    """Interactive TUI dashboard for ProfilePilot.

    Uses the curses library to provide a full-screen terminal interface for
    browsing and managing browser profiles. Supports keyboard navigation,
    search filtering, and quick actions.

    Attributes:
        config: GlobalConfig instance for settings.
        display: Display instance (used for non-curses output).
    """

    # Color pair indices
    COLOR_HEADER = 1
    COLOR_HIGHLIGHT = 2
    COLOR_SUCCESS = 3
    COLOR_WARNING = 4
    COLOR_ERROR = 5
    COLOR_INFO = 6
    COLOR_DIM = 7
    COLOR_BORDER = 8
    COLOR_KEY = 9

    # Key mappings
    KEY_QUIT = ord("q")
    KEY_REFRESH = ord("r")
    KEY_CREATE = ord("c")
    KEY_DELETE = ord("d")
    KEY_LAUNCH = ord("l")
    KEY_SEARCH = ord("/")
    KEY_HELP = ord("h")
    KEY_UP = curses.KEY_UP
    KEY_DOWN = curses.KEY_DOWN
    KEY_ENTER = ord("\n") or curses.KEY_ENTER
    KEY_ESCAPE = 27
    KEY_NPAGE = curses.KEY_NPAGE
    KEY_PPAGE = curses.KEY_PPAGE

    def __init__(self, config: Optional[GlobalConfig] = None, display: Optional[Display] = None):
        """Initialize Dashboard.

        Args:
            config: Optional GlobalConfig instance.
            display: Optional Display instance.
        """
        self.config = config or GlobalConfig()
        self.display = display or Display()
        self.profiles: List[Dict[str, Any]] = []
        self.filtered_profiles: List[Dict[str, Any]] = []
        self.selected_index = 0
        self.scroll_offset = 0
        self.search_query = ""
        self.search_mode = False
        self.status_message = ""
        self.status_time = 0
        self.running = True

    def _init_colors(self, stdscr: Any) -> None:
        """Initialize color pairs for the dashboard.

        Args:
            stdscr: The main curses window.
        """
        curses.start_color()
        curses.use_default_colors()

        # Check if terminal supports colors
        if curses.has_colors():
            curses.init_pair(self.COLOR_HEADER, curses.COLOR_CYAN, -1)
            curses.init_pair(self.COLOR_HIGHLIGHT, curses.COLOR_BLACK, curses.COLOR_WHITE)
            curses.init_pair(self.COLOR_SUCCESS, curses.COLOR_GREEN, -1)
            curses.init_pair(self.COLOR_WARNING, curses.COLOR_YELLOW, -1)
            curses.init_pair(self.COLOR_ERROR, curses.COLOR_RED, -1)
            curses.init_pair(self.COLOR_INFO, curses.COLOR_BLUE, -1)
            curses.init_pair(self.COLOR_DIM, curses.COLOR_GRAY if hasattr(curses, "COLOR_GRAY") else 8, -1)
            curses.init_pair(self.COLOR_BORDER, curses.COLOR_BLUE, -1)
            curses.init_pair(self.COLOR_KEY, curses.COLOR_MAGENTA, -1)

    def _refresh_profiles(self) -> None:
        """Reload the profile list from disk."""
        from profilepilot.core.manager import ProfileManager
        manager = ProfileManager(config=self.config, display=self.display)
        self.profiles = manager.list_profiles()
        self._apply_filter()

    def _apply_filter(self) -> None:
        """Apply the current search filter to the profile list."""
        if not self.search_query:
            self.filtered_profiles = list(self.profiles)
        else:
            query = self.search_query.lower()
            self.filtered_profiles = [
                p for p in self.profiles
                if query in p["name"].lower()
                or query in p["browser"].lower()
            ]
        # Clamp selection
        if self.filtered_profiles:
            self.selected_index = min(self.selected_index, len(self.filtered_profiles) - 1)
        else:
            self.selected_index = 0

    def _set_status(self, message: str) -> None:
        """Set a temporary status message.

        Args:
            message: The status message to display.
        """
        self.status_message = message
        self.status_time = time.time()

    def _draw_header(self, stdscr: Any, max_y: int, max_x: int) -> int:
        """Draw the dashboard header.

        Args:
            stdscr: The main curses window.
            max_y: Maximum y coordinate.
            max_x: Maximum x coordinate.

        Returns:
            Y coordinate after the header.
        """
        # Title bar
        title = " ProfilePilot Dashboard "
        try:
            stdscr.attron(curses.color_pair(self.COLOR_HEADER) | curses.A_BOLD)
            stdscr.addstr(0, 0, title)
            stdscr.attroff(curses.color_pair(self.COLOR_HEADER) | curses.A_BOLD)
        except curses.error:
            stdscr.addstr(0, 0, title)

        # Version
        version = f"v1.0.0"
        stdscr.addstr(0, max_x - len(version) - 1, version)

        # Separator
        stdscr.addstr(1, 0, "-" * max_x)

        # Summary line
        total = len(self.profiles)
        total_size = sum(p.get("size", 0) for p in self.profiles)
        browsers = {}
        for p in self.profiles:
            b = p.get("browser", "unknown")
            browsers[b] = browsers.get(b, 0) + 1

        summary = f" Profiles: {total}  |  Total Size: {self.display.format_size(total_size)}  |  "
        summary += "  ".join(f"{b}: {c}" for b, c in sorted(browsers.items()))
        stdscr.addstr(2, 0, summary[:max_x - 1])

        stdscr.addstr(3, 0, "-" * max_x)
        return 4

    def _draw_table_header(self, stdscr: Any, y: int, max_x: int) -> int:
        """Draw the profile table header.

        Args:
            stdscr: The main curses window.
            y: Starting y coordinate.
            max_x: Maximum x coordinate.

        Returns:
            Y coordinate after the header.
        """
        headers = [
            ("Name", 20),
            ("Browser", 10),
            ("Size", 10),
            ("Created", 16),
            ("Last Used", 16),
            ("Launches", 8),
        ]

        x = 1
        for header, width in headers:
            try:
                stdscr.attron(curses.A_BOLD)
                stdscr.addstr(y, x, header.ljust(width)[:width])
                stdscr.attroff(curses.A_BOLD)
            except curses.error:
                pass
            x += width + 2

        return y + 1

    def _draw_profile_row(
        self, stdscr: Any, y: int, profile: Dict[str, Any], selected: bool, max_x: int
    ) -> None:
        """Draw a single profile row in the table.

        Args:
            stdscr: The main curses window.
            y: Y coordinate for the row.
            profile: Profile data dictionary.
            selected: Whether this row is currently selected.
            max_x: Maximum x coordinate.
        """
        if selected:
            try:
                stdscr.attron(curses.color_pair(self.COLOR_HIGHLIGHT))
            except curses.error:
                pass

        name = profile.get("name", "")[:18]
        browser = profile.get("browser", "unknown")[:8]
        size = self.display.format_size(profile.get("size", 0))[:8]
        created = self.display.format_timestamp(profile.get("created_at", 0))[:14]
        last_used = self.display.format_timestamp(profile.get("last_used", 0))[:14]
        launches = str(profile.get("launch_count", 0))

        row = f" {name:<20}  {browser:<10}  {size:<10}  {created:<16}  {last_used:<16}  {launches:<8}"
        try:
            stdscr.addstr(y, 0, row[:max_x - 1])
        except curses.error:
            pass

        if selected:
            try:
                stdscr.attroff(curses.color_pair(self.COLOR_HIGHLIGHT))
            except curses.error:
                pass

    def _draw_footer(self, stdscr: Any, max_y: int, max_x: int) -> None:
        """Draw the dashboard footer with keyboard shortcuts.

        Args:
            stdscr: The main curses window.
            max_y: Maximum y coordinate.
            max_x: Maximum x coordinate.
        """
        footer_y = max_y - 2

        # Status message (if recent)
        if self.status_message and (time.time() - self.status_time) < 5:
            try:
                stdscr.attron(curses.color_pair(self.COLOR_SUCCESS))
                stdscr.addstr(footer_y, 0, f" {self.status_message}")
                stdscr.attroff(curses.color_pair(self.COLOR_SUCCESS))
            except curses.error:
                pass
            footer_y = max_y - 3

        # Search indicator
        if self.search_mode:
            search_text = f" Search: {self.search_query}_"
            try:
                stdscr.attron(curses.color_pair(self.COLOR_WARNING) | curses.A_BOLD)
                stdscr.addstr(footer_y, 0, search_text)
                stdscr.attroff(curses.color_pair(self.COLOR_WARNING) | curses.A_BOLD)
            except curses.error:
                pass
            footer_y -= 1

        # Keybindings
        keys = " [q]Quit  [r]Refresh  [c]Create  [d]Delete  [l]Launch  [/]Search  [h]Help  [Up/Down]Navigate"
        try:
            stdscr.addstr(max_y - 1, 0, keys[:max_x - 1])
        except curses.error:
            pass

    def _draw_help_overlay(self, stdscr: Any, max_y: int, max_x: int) -> None:
        """Draw a help overlay in the center of the screen.

        Args:
            stdscr: The main curses window.
            max_y: Maximum y coordinate.
            max_x: Maximum x coordinate.
        """
        help_lines = [
            "ProfilePilot Dashboard - Help",
            "",
            "Navigation:",
            "  Up/Down     - Move selection",
            "  PgUp/PgDn   - Scroll page",
            "  Enter       - Launch selected profile",
            "",
            "Actions:",
            "  [c]         - Create new profile",
            "  [d]         - Delete selected profile",
            "  [l]         - Launch selected profile",
            "  [r]         - Refresh profile list",
            "  [/]         - Search/filter profiles",
            "  [q]         - Quit dashboard",
            "  [h]         - Toggle this help",
            "",
            "Press any key to close...",
        ]

        overlay_h = len(help_lines) + 4
        overlay_w = min(50, max_x - 4)
        start_y = (max_y - overlay_h) // 2
        start_x = (max_x - overlay_w) // 2

        # Draw overlay background
        try:
            stdscr.attron(curses.color_pair(self.COLOR_BORDER))
            for i in range(overlay_h):
                stdscr.addstr(start_y + i, start_x, " " * overlay_w)
            stdscr.attroff(curses.color_pair(self.COLOR_BORDER))
        except curses.error:
            pass

        # Draw help text
        for i, line in enumerate(help_lines):
            if start_y + i + 2 < max_y:
                try:
                    if i == 0:
                        stdscr.attron(curses.A_BOLD)
                    stdscr.addstr(start_y + i + 2, start_x + 2, line[:overlay_w - 4])
                    if i == 0:
                        stdscr.attroff(curses.A_BOLD)
                except curses.error:
                    pass

    def _handle_create(self, stdscr: Any) -> None:
        """Handle profile creation from the dashboard.

        Args:
            stdscr: The main curses window.
        """
        # Simple inline creation
        curses.curs_set(1)
        stdscr.move(curses.LINES - 3, 10)
        stdscr.clrtoeol()
        stdscr.addstr(curses.LINES - 3, 0, " Create profile - Name: ")
        curses.echo()
        name = stdscr.getstr(curses.LINES - 3, 24, 30).decode("utf-8").strip()
        curses.noecho()
        curses.curs_set(0)

        if not name:
            self._set_status("Create cancelled: empty name")
            return

        try:
            from profilepilot.core.manager import ProfileManager
            manager = ProfileManager(config=self.config, display=self.display)
            manager.create_profile(name)
            self._set_status(f"Created profile '{name}'")
            self._refresh_profiles()
        except (ValueError, RuntimeError) as e:
            self._set_status(f"Error: {e}")

    def _handle_delete(self, stdscr: Any) -> None:
        """Handle profile deletion from the dashboard.

        Args:
            stdscr: The main curses window.
        """
        if not self.filtered_profiles:
            self._set_status("No profiles to delete")
            return

        profile = self.filtered_profiles[self.selected_index]
        name = profile["name"]

        # Confirmation
        stdscr.move(curses.LINES - 3, 0)
        stdscr.clrtoeol()
        stdscr.addstr(curses.LINES - 3, 0, f" Delete '{name}'? [y/N]: ")
        curses.echo()
        response = stdscr.getstr(curses.LINES - 3, 20 + len(name), 5).decode("utf-8").strip().lower()
        curses.noecho()

        if response in ("y", "yes"):
            try:
                from profilepilot.core.manager import ProfileManager
                manager = ProfileManager(config=self.config, display=self.display)
                manager.delete_profile(name, force=True)
                self._set_status(f"Deleted profile '{name}'")
                self._refresh_profiles()
            except (ValueError, RuntimeError) as e:
                self._set_status(f"Error: {e}")
        else:
            self._set_status("Delete cancelled")

    def _handle_launch(self, stdscr: Any) -> None:
        """Handle profile launch from the dashboard.

        Args:
            stdscr: The main curses window.
        """
        if not self.filtered_profiles:
            self._set_status("No profiles to launch")
            return

        profile = self.filtered_profiles[self.selected_index]
        name = profile["name"]

        try:
            from profilepilot.core.manager import ProfileManager
            manager = ProfileManager(config=self.config, display=self.display)
            manager.launch_profile(name)
            self._set_status(f"Launched profile '{name}'")
            self._refresh_profiles()
        except (ValueError, RuntimeError) as e:
            self._set_status(f"Error: {e}")

    def _handle_search(self, stdscr: Any) -> None:
        """Handle search mode toggle.

        Args:
            stdscr: The main curses window.
        """
        self.search_mode = not self.search_mode
        if self.search_mode:
            self.search_query = ""
            curses.curs_set(1)
        else:
            curses.curs_set(0)
            self._apply_filter()

    def run(self) -> None:
        """Run the interactive dashboard.

        This is the main entry point for the TUI dashboard. It initializes
        curses, sets up the display, and runs the main event loop.
        """
        # Load profiles before starting curses
        self._refresh_profiles()

        try:
            curses.wrapper(self._run_loop)
        except curses.error as e:
            # Fallback if curses fails
            self.display.print_error(f"TUI error: {e}")
            self.display.print_info("Falling back to list view...")
            self._fallback_display()

    def _run_loop(self, stdscr: Any) -> None:
        """Main event loop for the dashboard.

        Args:
            stdscr: The main curses window.
        """
        # Setup
        curses.curs_set(0)
        stdscr.nodelay(True)
        stdscr.timeout(100)
        self._init_colors(stdscr)

        # Clear screen
        stdscr.clear()

        show_help = False

        while self.running:
            max_y, max_x = stdscr.getmaxyx()

            # Handle input
            try:
                key = stdscr.getch()
            except curses.error:
                key = -1

            if key != -1:
                if show_help:
                    show_help = False
                    continue

                if key == self.KEY_QUIT:
                    self.running = False
                elif key == self.KEY_REFRESH:
                    self._refresh_profiles()
                    self._set_status("Refreshed")
                elif key == self.KEY_CREATE:
                    self._handle_create(stdscr)
                elif key == self.KEY_DELETE:
                    self._handle_delete(stdscr)
                elif key == self.KEY_LAUNCH or key == self.KEY_ENTER:
                    self._handle_launch(stdscr)
                elif key == self.KEY_SEARCH:
                    self._handle_search(stdscr)
                elif key == self.KEY_HELP:
                    show_help = not show_help
                elif key == self.KEY_UP:
                    if self.filtered_profiles:
                        self.selected_index = max(0, self.selected_index - 1)
                        if self.selected_index < self.scroll_offset:
                            self.scroll_offset = self.selected_index
                elif key == self.KEY_DOWN:
                    if self.filtered_profiles:
                        self.selected_index = min(
                            len(self.filtered_profiles) - 1,
                            self.selected_index + 1,
                        )
                        visible_rows = max_y - 9
                        if self.selected_index >= self.scroll_offset + visible_rows:
                            self.scroll_offset = self.selected_index - visible_rows + 1
                elif key == self.KEY_NPAGE:
                    if self.filtered_profiles:
                        visible_rows = max_y - 9
                        self.selected_index = min(
                            len(self.filtered_profiles) - 1,
                            self.selected_index + visible_rows,
                        )
                        self.scroll_offset = self.selected_index
                elif key == self.KEY_PPAGE:
                    if self.filtered_profiles:
                        visible_rows = max_y - 9
                        self.selected_index = max(0, self.selected_index - visible_rows)
                        self.scroll_offset = self.selected_index
                elif key == self.KEY_ESCAPE:
                    if self.search_mode:
                        self._handle_search(stdscr)
                    else:
                        self.running = False
                elif self.search_mode and 32 <= key <= 126:
                    self.search_query += chr(key)
                    self._apply_filter()
                elif self.search_mode and key == curses.KEY_BACKSPACE:
                    if self.search_query:
                        self.search_query = self.search_query[:-1]
                        self._apply_filter()

            # Draw
            stdscr.clear()
            y = self._draw_header(stdscr, max_y, max_x)
            y = self._draw_table_header(stdscr, y, max_x)

            # Draw profile rows
            visible_rows = max_y - 9
            end_idx = min(self.scroll_offset + visible_rows, len(self.filtered_profiles))

            for i in range(self.scroll_offset, end_idx):
                row_y = y + (i - self.scroll_offset)
                if row_y >= max_y - 3:
                    break
                selected = (i == self.selected_index)
                self._draw_profile_row(stdscr, row_y, self.filtered_profiles[i], selected, max_x)

            # Navigation indicator
            if len(self.filtered_profiles) > visible_rows:
                nav_text = f" ({self.selected_index + 1}/{len(self.filtered_profiles)}) "
                stdscr.addstr(max_y - 3, max_x - len(nav_text) - 1, nav_text)

            # Empty state
            if not self.filtered_profiles:
                if self.search_query:
                    empty_text = f" No profiles matching '{self.search_query}'"
                else:
                    empty_text = " No profiles found. Press [c] to create one."
                stdscr.addstr(y + 2, 2, empty_text)

            self._draw_footer(stdscr, max_y, max_x)

            if show_help:
                self._draw_help_overlay(stdscr, max_y, max_x)

            stdscr.refresh()

        # Cleanup
        curses.curs_set(1)
        curses.endwin()

    def _fallback_display(self) -> None:
        """Fallback display when curses is not available."""
        if not self.profiles:
            self.display.print_info("No profiles found.")
            return

        headers = ["Name", "Browser", "Size", "Created", "Last Used", "Launches"]
        rows = []
        for p in self.profiles:
            rows.append([
                p.get("name", ""),
                p.get("browser", ""),
                self.display.format_size(p.get("size", 0)),
                self.display.format_timestamp(p.get("created_at", 0)),
                self.display.format_timestamp(p.get("last_used", 0)),
                str(p.get("launch_count", 0)),
            ])
        print(self.display.table(headers, rows))
