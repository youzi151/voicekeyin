# VoiceKeyIn

A small Python utility project for capturing voice input and converting it into keyboard input (voice-to-keystroke). The repository contains the application code, packaging configuration, and helper utilities. Speech-to-text functionality is implemented using [faster-whisper](https://github.com/SYSTRAN/faster-whisper) with Whisper models.


## Project overview

This project provides a core module that handles audio capture and translates recognized speech into simulated keyboard events. It is organized to support both development (running from source) and packaging (creating a standalone executable with PyInstaller).

## Main features

- Capture voice/audio input
- Convert speech to text and inject as keyboard input (typing/emulating keypresses)
- Simple command-line entry and packaging support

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
