# Force Shutdown Timer

A polished desktop app for Windows that schedules a force shutdown of your PC after a chosen time.

## Features

- **Duration menu** — pick from 1 minute up to 24 hours from a dropdown
- **Live shutdown time** — the app shows the exact clock time your PC will turn off, updated as you change the timer
- **Manual override** — set hours / minutes / seconds yourself
- **Live countdown ring** — visual countdown while armed
- **Cancel anytime** — abort a scheduled shutdown
- **Confirmation dialog** — shows the shutdown time before arming

## Usage

The simplest way is the prebuilt binary:

```
dist\ShutdownTimer.exe
```

No installation required — Python and everything else is bundled inside the exe. Copy the exe to any Windows PC and double-click it.

Or run from source (Python 3.8+):

```
python shutdown_timer.py
```

## Building the exe yourself

```
pip install pyinstaller
python make_icon.py                      # regenerate the .ico (optional)
python -m PyInstaller --onefile --windowed ^
  --icon shutdown_timer.ico ^
  --add-data "shutdown_timer.ico;." ^
  --name ShutdownTimer shutdown_timer.py
```

The binary lands in `dist\ShutdownTimer.exe`.

## Safety

- A shutdown is **forced** (`shutdown /s /f`) — running programs close without saving, so **save your work** before arming the timer.
- The shutdown can be cancelled from the app before it fires, or from any terminal with `shutdown /a`.

## License

MIT
