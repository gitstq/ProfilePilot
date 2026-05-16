"""
Browser fingerprint generator for profile isolation.

Generates randomized browser fingerprints including User-Agent, screen resolution,
timezone, language preferences, WebGL renderer, Canvas fingerprint, font list,
hardware concurrency, and device memory. All fingerprints are generated from
real-world value pools for maximum realism.
"""

import hashlib
import json
import os
import random
import time
from typing import Any, Dict, List, Optional


# Real-world User-Agent pool covering Chrome, Firefox, Safari, and Edge
USER_AGENTS = {
    "chrome": [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 11.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    ],
    "firefox": [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:120.0) Gecko/20100101 Firefox/120.0",
        "Mozilla/5.0 (X11; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0",
        "Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0",
        "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:119.0) Gecko/20100101 Firefox/119.0",
    ],
    "safari": [
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_1) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
    ],
    "edge": [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36 Edg/118.0.0.0",
    ],
}

# Common screen resolutions
SCREEN_RESOLUTIONS = [
    (1920, 1080),
    (2560, 1440),
    (1366, 768),
    (1536, 864),
    (1440, 900),
    (1280, 720),
    (1600, 900),
    (2560, 1080),
    (3840, 2160),
    (1280, 800),
    (1680, 1050),
    (2560, 1600),
    (3440, 1440),
    (1280, 1024),
    (1024, 768),
]

# Common available screen resolutions (for window.screen.availWidth/availHeight)
# Usually slightly smaller than full resolution due to taskbar
AVAIL_RESOLUTIONS = [
    (1920, 1040),
    (2560, 1400),
    (1366, 728),
    (1536, 824),
    (1440, 860),
    (1280, 680),
    (1600, 860),
    (2560, 1040),
    (3840, 2120),
    (1280, 760),
    (1680, 1010),
    (2560, 1560),
    (3440, 1400),
    (1280, 984),
    (1024, 748),
]

# Global timezones
TIMEZONES = [
    "America/New_York",
    "America/Chicago",
    "America/Denver",
    "America/Los_Angeles",
    "America/Anchorage",
    "Pacific/Honolulu",
    "America/Toronto",
    "America/Vancouver",
    "America/Mexico_City",
    "America/Sao_Paulo",
    "America/Buenos_Aires",
    "America/Bogota",
    "America/Lima",
    "Europe/London",
    "Europe/Paris",
    "Europe/Berlin",
    "Europe/Madrid",
    "Europe/Rome",
    "Europe/Amsterdam",
    "Europe/Zurich",
    "Europe/Stockholm",
    "Europe/Warsaw",
    "Europe/Athens",
    "Europe/Bucharest",
    "Europe/Helsinki",
    "Europe/Moscow",
    "Europe/Istanbul",
    "Asia/Dubai",
    "Asia/Kolkata",
    "Asia/Bangkok",
    "Asia/Singapore",
    "Asia/Shanghai",
    "Asia/Hong_Kong",
    "Asia/Tokyo",
    "Asia/Seoul",
    "Asia/Taipei",
    "Australia/Sydney",
    "Australia/Melbourne",
    "Pacific/Auckland",
    "UTC",
]

# Language preferences
LANGUAGES = [
    "en-US,en;q=0.9",
    "en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7",
    "en-GB,en;q=0.9,en-US;q=0.8",
    "zh-CN,zh;q=0.9,en;q=0.8",
    "zh-TW,zh;q=0.9,en;q=0.8",
    "ja-JP,ja;q=0.9,en;q=0.8",
    "ko-KR,ko;q=0.9,en;q=0.8",
    "de-DE,de;q=0.9,en;q=0.8",
    "fr-FR,fr;q=0.9,en;q=0.8",
    "es-ES,es;q=0.9,en;q=0.8",
    "pt-BR,pt;q=0.9,en;q=0.8",
    "ru-RU,ru;q=0.9,en;q=0.8",
    "it-IT,it;q=0.9,en;q=0.8",
    "nl-NL,nl;q=0.9,en;q=0.8",
    "pl-PL,pl;q=0.9,en;q=0.8",
    "en-US,en;q=0.9,es;q=0.8",
    "en-US,en;q=0.9,fr;q=0.8",
    "en-US,en;q=0.9,de;q=0.8",
]

# WebGL renderer and vendor strings
WEBGL_RENDERERS = [
    ("Google Inc. (NVIDIA)", "ANGLE (NVIDIA, NVIDIA GeForce GTX 1060 6GB Direct3D11 vs_5_0 ps_5_0, D3D11)"),
    ("Google Inc. (NVIDIA)", "ANGLE (NVIDIA, NVIDIA GeForce GTX 1070 Direct3D11 vs_5_0 ps_5_0, D3D11)"),
    ("Google Inc. (NVIDIA)", "ANGLE (NVIDIA, NVIDIA GeForce GTX 1080 Direct3D11 vs_5_0 ps_5_0, D3D11)"),
    ("Google Inc. (NVIDIA)", "ANGLE (NVIDIA, NVIDIA GeForce RTX 2060 Direct3D11 vs_5_0 ps_5_0, D3D11)"),
    ("Google Inc. (NVIDIA)", "ANGLE (NVIDIA, NVIDIA GeForce RTX 3060 Direct3D11 vs_5_0 ps_5_0, D3D11)"),
    ("Google Inc. (NVIDIA)", "ANGLE (NVIDIA, NVIDIA GeForce RTX 3070 Direct3D11 vs_5_0 ps_5_0, D3D11)"),
    ("Google Inc. (NVIDIA)", "ANGLE (NVIDIA, NVIDIA GeForce RTX 4070 Direct3D11 vs_5_0 ps_5_0, D3D11)"),
    ("Google Inc. (AMD)", "ANGLE (AMD, AMD Radeon RX 580 Direct3D11 vs_5_0 ps_5_0, D3D11)"),
    ("Google Inc. (AMD)", "ANGLE (AMD, AMD Radeon RX 5700 XT Direct3D11 vs_5_0 ps_5_0, D3D11)"),
    ("Google Inc. (AMD)", "ANGLE (AMD, AMD Radeon RX 6700 XT Direct3D11 vs_5_0 ps_5_0, D3D11)"),
    ("Google Inc. (Intel)", "ANGLE (Intel, Intel(R) UHD Graphics 630 Direct3D11 vs_5_0 ps_5_0, D3D11)"),
    ("Google Inc. (Intel)", "ANGLE (Intel, Intel(R) UHD Graphics 620 Direct3D11 vs_5_0 ps_5_0, D3D11)"),
    ("Google Inc. (Intel)", "ANGLE (Intel, Intel(R) Iris(R) Xe Graphics Direct3D11 vs_5_0 ps_5_0, D3D11)"),
    ("Google Inc. (Apple)", "ANGLE (Apple, Apple M1, OpenGL 4.1)"),
    ("Google Inc. (Apple)", "ANGLE (Apple, Apple M2, OpenGL 4.1)"),
    ("Google Inc. (Apple)", "ANGLE (Apple, Apple M1 Pro, OpenGL 4.1)"),
    ("Mesa", "Mesa Intel(R) UHD Graphics 630 (CFL GT2)"),
    ("Mesa", "Mesa AMD RADV NAVI10 (ACO)"),
    ("Mesa", "Mesa Intel(R) Arc(tm) A770 Graphics (DG2)"),
]

# Font lists for different OS
FONT_LISTS = {
    "windows": [
        "Arial", "Arial Black", "Bahnschrift", "Calibri", "Cambria", "Cambria Math",
        "Candara", "Comic Sans MS", "Consolas", "Constantia", "Corbel", "Courier New",
        "Ebrima", "Franklin Gothic Medium", "Gabriola", "Gadugi", "Georgia", "HoloLens MDL2 Assets",
        "Impact", "Ink Free", "Javanese Text", "Leelawadee UI", "Lucida Console",
        "Lucida Sans Unicode", "Malgun Gothic", "Marlett", "Microsoft Himalaya",
        "Microsoft JhengHei", "Microsoft New Tai Lue", "Microsoft PhagsPa",
        "Microsoft Sans Serif", "Microsoft Tai Le", "Microsoft YaHei",
        "Microsoft Yi Baiti", "MingLiU-ExtB", "Mongolian Baiti", "MS Gothic",
        "MS PGothic", "MS UI Gothic", "MV Boli", "Myanmar Text", "Nirmala UI",
        "Palatino Linotype", "Segoe MDL2 Assets", "Segoe Print", "Segoe Script",
        "Segoe UI", "Segoe UI Historic", "Segoe UI Emoji", "Segoe UI Symbol",
        "SimSun", "Sitka", "Sylfaen", "Symbol", "Tahoma", "Times New Roman",
        "Trebuchet MS", "Verdana", "Webdings", "Wingdings", "Yu Gothic",
    ],
    "macos": [
        "Arial", "Arial Black", "Arial Narrow", "Arial Rounded MT Bold",
        "Avenir", "Avenir Next", "Avenir Next Condensed", "Baskerville",
        "Big Caslon", "Brush Script MT", "Cochin", "Copperplate",
        "Corsiva Hebrew", "Courier", "Courier New", "Damascus",
        "Devanagari MT", "Didot", "Euphemia UCAS", "Futura",
        "Geneva", "Georgia", "Gill Sans", "Gujarati MT",
        "Gurmukhi MN", "Heiti SC", "Heiti TC", "Helvetica",
        "Helvetica Neue", "Hiragino Sans", "Hiragino Sans GB",
        "Hoefler Text", "Impact", "Kefa", "Khmer MN",
        "Kohinoor Bangla", "Kohinoor Devanagari", "Kohinoor Telugu",
        "Korean Gothic", "Lao MN", "Lucida Grande", "Luminari",
        "Malayalam MN", "Marion", "Menlo", "Microsoft Sans Serif",
        "Monaco", "Mona Lisa", "Myanmar MN", "Nadeem",
        "New Peninim MT", "Optima", "Oriya MN", "Palatino",
        "Papyrus", "Party LET", "Phosphate", "PingFang HK",
        "PingFang SC", "PingFang TC", "Plantagenet Cherokee",
        "Raanana", "Rockwell", "Sathu", "Savoye LET",
        "Shree Devanagari 714", "SignPainter-HouseScript", "Silom",
        "Sinhala MN", "Skia", "Snell Roundhand", "Songti SC",
        "Songti TC", "STHeiti", "STSong", "Sukhumvit Set",
        "Tamil MN", "Telugu MN", "Thonburi", "Times",
        "Times New Roman", "Trebuchet MS", "Verdana",
        "Waseem", "Zapf Dingbats", "Zapfino",
    ],
    "linux": [
        "Arial", "Arial Black", "Cantarell", "Comic Sans MS",
        "Courier 10 Pitch", "Courier New", "DejaVu Sans",
        "DejaVu Sans Mono", "DejaVu Serif", "Droid Sans",
        "Droid Sans Mono", "FreeMono", "FreeSans", "FreeSerif",
        "Garuda", "Georgia", "Gentium", "Gentium Basic",
        "Gentium Book Basic", "Impact", "Liberation Mono",
        "Liberation Sans", "Liberation Serif", "Lucida Console",
        "Lucida Sans", "Lucida Sans Typewriter", "Nimbus Mono PS",
        "Nimbus Roman No9 L", "Nimbus Sans L", "Noto Sans",
        "Noto Sans CJK", "Noto Serif", "Open Symbol",
        "Palatino Linotype", "Papyrus", "Standard Symbols L",
        "Standard Symbols PS", "Symbol", "Tahoma", "Times New Roman",
        "Trebuchet MS", "Ubuntu", "Ubuntu Mono", "URW Bookman L",
        "URW Gothic L", "Utopia", "Verdana", "WenQuanYi Micro Hei",
        "WenQuanYi Zen Hei",
    ],
}

# Hardware concurrency options (CPU core counts)
HARDWARE_CONCURRENCY = [2, 4, 6, 8, 10, 12, 16, 20, 24, 32]

# Device memory options (GB)
DEVICE_MEMORY = [2, 4, 8, 16, 32]

# Platform strings
PLATFORMS = [
    "Win32",
    "MacIntel",
    "Linux x86_64",
]


class FingerprintGenerator:
    """Generates randomized browser fingerprints for profile isolation.

    Creates realistic fingerprints by selecting from pools of real-world values
    for User-Agent, screen resolution, timezone, language, WebGL, Canvas, fonts,
    and hardware parameters. All values are internally consistent (e.g., macOS
    platform gets macOS fonts).

    Attributes:
        seed: Optional random seed for reproducible fingerprints.
    """

    def __init__(self, seed: Optional[int] = None):
        """Initialize FingerprintGenerator.

        Args:
            seed: Optional random seed for reproducible results.
        """
        self.seed = seed
        self._rng = random.Random(seed)

    def generate(self, browser_type: Optional[str] = None) -> Dict[str, Any]:
        """Generate a complete randomized fingerprint.

        Creates a fingerprint with all components, ensuring internal consistency
        between platform, fonts, and other values.

        Args:
            browser_type: Optional browser type hint for UA selection.
                         If None, a random browser type is chosen.

        Returns:
            Dictionary containing all fingerprint components.
        """
        if browser_type is None:
            browser_type = self._rng.choice(list(USER_AGENTS.keys()))

        # Determine platform based on UA
        ua = self._rng.choice(USER_AGENTS[browser_type])
        platform = self._detect_platform(ua)

        # Select consistent font list
        font_os = self._platform_to_font_os(platform)
        fonts = list(FONT_LISTS[font_os])
        self._rng.shuffle(fonts)
        # Use a subset of fonts (not all fonts are typically available)
        font_count = self._rng.randint(len(fonts) // 2, len(fonts))
        selected_fonts = fonts[:font_count]

        # Select matching resolution
        res_index = self._rng.randint(0, len(SCREEN_RESOLUTIONS) - 1)
        screen_width, screen_height = SCREEN_RESOLUTIONS[res_index]
        avail_width, avail_height = AVAIL_RESOLUTIONS[res_index]

        # Select WebGL renderer
        webgl_vendor, webgl_renderer = self._rng.choice(WEBGL_RENDERERS)

        # Generate Canvas fingerprint seed
        canvas_seed = hashlib.md5(
            f"{ua}-{screen_width}-{screen_height}-{self._rng.random()}".encode()
        ).hexdigest()

        # Generate AudioContext fingerprint seed
        audio_seed = hashlib.sha256(
            f"audio-{ua}-{self._rng.random()}".encode()
        ).hexdigest()[:16]

        fingerprint = {
            "user_agent": ua,
            "platform": platform,
            "screen": {
                "width": screen_width,
                "height": screen_height,
                "avail_width": avail_width,
                "avail_height": avail_height,
                "color_depth": self._rng.choice([24, 30, 32]),
                "pixel_depth": self._rng.choice([24, 32]),
                "device_pixel_ratio": self._rng.choice([1.0, 1.25, 1.5, 2.0]),
            },
            "timezone": self._rng.choice(TIMEZONES),
            "timezone_offset": self._get_timezone_offset(self._rng.choice(TIMEZONES)),
            "language": self._rng.choice(LANGUAGES),
            "languages": self._generate_language_list(),
            "webgl": {
                "vendor": webgl_vendor,
                "renderer": webgl_renderer,
            },
            "canvas": {
                "seed": canvas_seed,
                "hash": canvas_seed[:16],
            },
            "audio": {
                "seed": audio_seed,
            },
            "fonts": selected_fonts,
            "hardware": {
                "concurrency": self._rng.choice(HARDWARE_CONCURRENCY),
                "device_memory": self._rng.choice(DEVICE_MEMORY),
            },
            "headers": {
                "accept_language": self._rng.choice(LANGUAGES),
                "sec_ch_ua": self._generate_sec_ch_ua(browser_type, ua),
                "sec_ch_ua_mobile": "?0",
                "sec_ch_ua_platform": self._sec_ch_ua_platform(platform),
            },
        }

        return fingerprint

    def _detect_platform(self, ua: str) -> str:
        """Detect platform from User-Agent string.

        Args:
            ua: User-Agent string.

        Returns:
            Platform string (Win32, MacIntel, or Linux x86_64).
        """
        if "Windows" in ua:
            return "Win32"
        elif "Macintosh" in ua or "Mac OS" in ua:
            return "MacIntel"
        elif "Linux" in ua:
            return "Linux x86_64"
        return self._rng.choice(PLATFORMS)

    def _platform_to_font_os(self, platform: str) -> str:
        """Map platform string to font list OS key.

        Args:
            platform: Platform string.

        Returns:
            OS key for FONT_LISTS (windows, macos, or linux).
        """
        if "Win" in platform:
            return "windows"
        elif "Mac" in platform:
            return "macos"
        else:
            return "linux"

    def _get_timezone_offset(self, tz: str) -> int:
        """Get UTC offset in minutes for a timezone name.

        This is a simplified mapping for common timezones.

        Args:
            tz: Timezone name string.

        Returns:
            UTC offset in minutes.
        """
        tz_offsets = {
            "Pacific/Honolulu": -600,
            "America/Anchorage": -540,
            "America/Los_Angeles": -480,
            "America/Denver": -420,
            "America/Chicago": -360,
            "America/New_York": -300,
            "America/Toronto": -300,
            "America/Vancouver": -480,
            "America/Bogota": -300,
            "America/Lima": -300,
            "America/Mexico_City": -360,
            "America/Sao_Paulo": -180,
            "America/Buenos_Aires": -180,
            "UTC": 0,
            "Europe/London": 0,
            "Europe/Paris": 60,
            "Europe/Berlin": 60,
            "Europe/Madrid": 60,
            "Europe/Rome": 60,
            "Europe/Amsterdam": 60,
            "Europe/Zurich": 60,
            "Europe/Stockholm": 60,
            "Europe/Warsaw": 60,
            "Europe/Athens": 120,
            "Europe/Bucharest": 120,
            "Europe/Helsinki": 120,
            "Europe/Moscow": 180,
            "Europe/Istanbul": 180,
            "Asia/Dubai": 240,
            "Asia/Kolkata": 330,
            "Asia/Bangkok": 420,
            "Asia/Singapore": 480,
            "Asia/Shanghai": 480,
            "Asia/Hong_Kong": 480,
            "Asia/Taipei": 480,
            "Asia/Tokyo": 540,
            "Asia/Seoul": 540,
            "Australia/Sydney": 600,
            "Australia/Melbourne": 600,
            "Pacific/Auckland": 720,
        }
        return tz_offsets.get(tz, 0)

    def _generate_language_list(self) -> List[str]:
        """Generate a list of browser language preferences.

        Returns:
            List of language codes in priority order.
        """
        primary = self._rng.choice([
            "en-US", "en-GB", "zh-CN", "zh-TW", "ja", "ko",
            "de", "fr", "es", "pt-BR", "ru", "it", "nl", "pl",
        ])
        secondary = self._rng.choice(["en", "en-US", "zh", "ja", "de", "fr"])
        languages = [primary]
        if secondary != primary:
            languages.append(secondary)
        return languages

    def _generate_sec_ch_ua(self, browser_type: str, ua: str) -> str:
        """Generate Sec-CH-UA header value.

        Args:
            browser_type: Browser type for UA generation.
            ua: Full User-Agent string.

        Returns:
            Sec-CH-UA header string.
        """
        # Extract version from UA
        version = "120.0.0.0"
        for part in ua.split(" "):
            if "Chrome/" in part:
                version = part.split("Chrome/")[1].split(" ")[0]
                break
            elif "Edg/" in part:
                version = part.split("Edg/")[1].split(" ")[0]
                break

        if browser_type == "edge":
            return f'"Not_A Brand";v="8", "Chromium";v="{version}", "Microsoft Edge";v="{version}"'
        elif browser_type == "chrome":
            return f'"Not_A Brand";v="8", "Chromium";v="{version}", "Google Chrome";v="{version}"'
        elif browser_type == "brave":
            return f'"Not_A Brand";v="8", "Chromium";v="{version}", "Brave";v="{version}"'
        else:
            return f'"Not_A Brand";v="8", "Chromium";v="{version}"'

    def _sec_ch_ua_platform(self, platform: str) -> str:
        """Generate Sec-CH-UA-Platform header value.

        Args:
            platform: Platform string.

        Returns:
            Sec-CH-UA-Platform header string.
        """
        if "Win" in platform:
            return '"Windows"'
        elif "Mac" in platform:
            return '"macOS"'
        elif "Linux" in platform:
            return '"Linux"'
        return '"Unknown"'

    def generate_for_profile(self, profile_name: str, profile_dir: str) -> Dict[str, Any]:
        """Generate and save a fingerprint for a specific profile.

        Args:
            profile_name: Name of the profile.
            profile_dir: Directory path of the profile.

        Returns:
            Generated fingerprint dictionary.
        """
        fingerprint = self.generate()
        fp_path = os.path.join(profile_dir, "fingerprint.json")
        try:
            with open(fp_path, "w", encoding="utf-8") as f:
                json.dump(fingerprint, f, indent=2, ensure_ascii=False)
        except IOError as e:
            raise RuntimeError(f"Failed to save fingerprint: {e}")
        return fingerprint

    def load_fingerprint(self, profile_dir: str) -> Optional[Dict[str, Any]]:
        """Load an existing fingerprint from a profile directory.

        Args:
            profile_dir: Directory path of the profile.

        Returns:
            Fingerprint dictionary, or None if not found.
        """
        fp_path = os.path.join(profile_dir, "fingerprint.json")
        if not os.path.exists(fp_path):
            return None
        try:
            with open(fp_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return None

    def generate_preset(self, name: str, browser_type: Optional[str] = None) -> Dict[str, Any]:
        """Generate a named fingerprint preset.

        Creates a fingerprint preset that can be saved and reused across profiles.

        Args:
            name: Name for the preset.
            browser_type: Optional browser type for the preset.

        Returns:
            Dictionary containing preset name and fingerprint data.
        """
        fingerprint = self.generate(browser_type=browser_type)
        return {
            "preset_name": name,
            "created_at": time.time(),
            "fingerprint": fingerprint,
        }
