# VoiceKeyIn

A small Python utility project for capturing voice input and converting it into keyboard input (voice-to-keystroke). The repository contains the application code, packaging configuration, and helper utilities. Speech-to-text functionality is implemented using [faster-whisper](https://github.com/SYSTRAN/faster-whisper) with Whisper models.


## Project overview

This project provides a core module that handles audio capture and translates recognized speech into simulated keyboard events. It is organized to support both development (running from source) and packaging (creating a standalone executable with PyInstaller).

## Main features

- Capture voice input through the default microphone
- Convert speech to text and paste it into the text input field

## Repository structure

- config.json — runtime configuration and settings
- icon.ico — application icon used for packaging
- main.spec — PyInstaller spec file for building an executable
- pyproject.toml — project metadata and dependencies
- version.txt — project version

src/
- entry.py — primary command-line entry point for running the application from source
- main.py — application entry used for packaging or launching a bundled app
- uzil/
  - invoker.py — small utility for invoking processes or helper commands used by the app
- voicekeyin/
  - voicekeyin.py — core implementation for audio capture, speech processing, and keyboard injection

Note: The above descriptions indicate where to look for the core logic and packaging helpers.

## Installation

1. Clone the repository:

   git clone <repo-url>

2. Install dependencies and the package (recommended in a virtual environment):

   python -m pip install -e .

Dependencies are declared in pyproject.toml.

## Usage

1. Once the program is launched, an icon will appear in the system tray to indicate it is running.
2. Select (focus) the text input field where you want the recognized speech to appear.
3. Press and hold the configured activation key (default: ctrl) — a short high-pitched beep will play to indicate recording has started.
4. Speak while holding the key.
5. When you release the key the recording stops.
6. After processing completes you will hear a short low-pitched beep, and the recognized text will be placed on the clipboard and automatically pasted into the focused text input field.
7. To exit the program, right-click the system tray icon and select "Quit".


## Running from source

- Run the CLI entry point:

  python src/main.py

Adjust command-line options or configuration in config.json as needed.

## Packaging

A PyInstaller spec (main.spec) is included to build a standalone executable. To build:

1. Install PyInstaller: python -m pip install pyinstaller
2. Build with the spec file: pyinstaller main.spec

The produced executable can be customized using the spec file and icon.ico.

## Development

- See src/voicekeyin/voicekeyin.py for the core logic.
- Update version.txt when making releases.
