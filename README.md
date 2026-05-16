# ProfileForge

Lightweight Browser Profile Management & Isolation Engine CLI

## Features

- Multi-browser support (Chrome, Edge, Firefox, Brave)
- Profile creation, deletion, cloning, and launching
- Browser fingerprint randomization
- Health checking and cleanup
- Statistics and analytics
- Interactive TUI dashboard
- JSON/CSV export
- Zero external dependencies

## Installation

```bash
pip install -e .
```

## Usage

```bash
profileforge init
profileforge create myprofile --browser chrome
profileforge list
profileforge launch myprofile
profileforge dashboard
```

## License

MIT
